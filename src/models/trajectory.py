"""
轨迹数据模型

定义轨迹和轨迹点的数据结构
"""

import numpy as np
from typing import List, Tuple, Optional
import uuid
from dataclasses import dataclass, field


@dataclass
class TrajectoryPoint:
    """轨迹点数据类"""

    position: np.ndarray  # 3D坐标 [x, y, z]
    normal: np.ndarray    # 表面法向量 [nx, ny, nz]
    tangent: Optional[np.ndarray] = None  # 切向量 [tx, ty, tz]
    cell_id: Optional[int] = None  # 所属三角面索引

    def __post_init__(self):
        """确保数组格式正确"""
        self.position = np.array(self.position, dtype=np.float64)
        self.normal = np.array(self.normal, dtype=np.float64)
        if self.tangent is not None:
            self.tangent = np.array(self.tangent, dtype=np.float64)

        # 归一化法向量
        norm = np.linalg.norm(self.normal)
        if norm > 1e-10:
            self.normal = self.normal / norm

        # 归一化切向量（如果存在）
        if self.tangent is not None:
            norm = np.linalg.norm(self.tangent)
            if norm > 1e-10:
                self.tangent = self.tangent / norm

    def distance_to(self, other: 'TrajectoryPoint') -> float:
        """计算到另一个点的距离"""
        return np.linalg.norm(self.position - other.position)

    def to_dict(self) -> dict:
        """转换为字典格式（用于序列化）"""
        data = {
            'position': self.position.tolist(),
            'normal': self.normal.tolist()
        }
        if self.tangent is not None:
            data['tangent'] = self.tangent.tolist()
        if self.cell_id is not None:
            data['cell_id'] = int(self.cell_id)
        return data

    @classmethod
    def from_dict(cls, data: dict) -> 'TrajectoryPoint':
        """从字典创建轨迹点"""
        return cls(
            position=np.array(data['position']),
            normal=np.array(data['normal']),
            tangent=np.array(data['tangent']) if 'tangent' in data else None,
            cell_id=data.get('cell_id')
        )


class Trajectory:
    """轨迹类"""

    def __init__(self,
                 width: float = 5.0,
                 fit_level: float = 1.0,
                 color: Tuple[float, float, float] = (1.0, 0.5, 0.0),
                 name: Optional[str] = None):
        """
        初始化轨迹

        Args:
            width: 轨迹宽度
            fit_level: 贴合度 (0.0-1.0)
            color: 显示颜色 RGB (0-1范围)
            name: 轨迹名称
        """
        self.id = str(uuid.uuid4())
        self.name = name or f"Trajectory_{self.id[:8]}"
        self.points: List[TrajectoryPoint] = []
        self.width = width
        self.fit_level = fit_level
        self.color = color
        self.metadata = {}

    def add_point(self, point: TrajectoryPoint):
        """
        添加轨迹点

        Args:
            point: 轨迹点对象
        """
        self.points.append(point)

        # 如果有至少两个点，计算最后一个点的切向量
        if len(self.points) >= 2:
            self._compute_tangent(len(self.points) - 1)

        # 更新倒数第二个点的切向量（如果存在）
        if len(self.points) >= 3:
            self._compute_tangent(len(self.points) - 2)

    def _compute_tangent(self, index: int):
        """
        计算指定点的切向量

        Args:
            index: 点索引
        """
        if index < 0 or index >= len(self.points):
            return

        # 边界处理
        if index == 0:
            # 第一个点：使用向前差分
            if len(self.points) > 1:
                tangent = self.points[1].position - self.points[0].position
        elif index == len(self.points) - 1:
            # 最后一个点：使用向后差分
            tangent = self.points[-1].position - self.points[-2].position
        else:
            # 中间点：使用中心差分
            tangent = self.points[index + 1].position - self.points[index - 1].position

        # 归一化并设置
        norm = np.linalg.norm(tangent)
        if norm > 1e-10:
            self.points[index].tangent = tangent / norm

    def compute_all_tangents(self):
        """重新计算所有点的切向量"""
        for i in range(len(self.points)):
            self._compute_tangent(i)

    def get_length(self) -> float:
        """计算轨迹总长度"""
        length = 0.0
        for i in range(len(self.points) - 1):
            length += self.points[i].distance_to(self.points[i + 1])
        return length

    def get_num_points(self) -> int:
        """获取轨迹点数量"""
        return len(self.points)

    def clear(self):
        """清空轨迹点"""
        self.points.clear()

    def resample(self, num_points: int):
        """
        重采样轨迹到指定点数

        Args:
            num_points: 目标点数
        """
        if len(self.points) < 2:
            return

        # 计算每段的累积长度
        cumulative_lengths = [0.0]
        for i in range(len(self.points) - 1):
            dist = self.points[i].distance_to(self.points[i + 1])
            cumulative_lengths.append(cumulative_lengths[-1] + dist)

        total_length = cumulative_lengths[-1]

        if total_length < 1e-10:
            return

        # 生成新的采样点
        new_points = []
        for i in range(num_points):
            # 目标长度
            target_length = (i / (num_points - 1)) * total_length

            # 找到对应的线段
            for j in range(len(cumulative_lengths) - 1):
                if cumulative_lengths[j] <= target_length <= cumulative_lengths[j + 1]:
                    # 线性插值
                    segment_start = cumulative_lengths[j]
                    segment_end = cumulative_lengths[j + 1]
                    t = (target_length - segment_start) / (segment_end - segment_start)

                    p0 = self.points[j]
                    p1 = self.points[j + 1]

                    position = (1 - t) * p0.position + t * p1.position
                    normal = (1 - t) * p0.normal + t * p1.normal

                    new_point = TrajectoryPoint(
                        position=position,
                        normal=normal
                    )
                    new_points.append(new_point)
                    break

        self.points = new_points
        self.compute_all_tangents()

    def to_dict(self) -> dict:
        """转换为字典格式（用于序列化）"""
        return {
            'id': self.id,
            'name': self.name,
            'width': float(self.width),
            'fit_level': float(self.fit_level),
            'color': list(self.color),
            'points': [p.to_dict() for p in self.points],
            'metadata': self.metadata
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Trajectory':
        """从字典创建轨迹"""
        trajectory = cls(
            width=data.get('width', 5.0),
            fit_level=data.get('fit_level', 1.0),
            color=tuple(data.get('color', (1.0, 0.5, 0.0))),
            name=data.get('name')
        )
        trajectory.id = data.get('id', str(uuid.uuid4()))
        trajectory.metadata = data.get('metadata', {})

        for point_data in data.get('points', []):
            trajectory.add_point(TrajectoryPoint.from_dict(point_data))

        return trajectory


if __name__ == "__main__":
    """测试轨迹数据结构"""

    # 创建轨迹
    trajectory = Trajectory(width=10.0, name="测试轨迹")

    # 添加一些点
    for i in range(5):
        point = TrajectoryPoint(
            position=[i * 10.0, 0.0, 0.0],
            normal=[0.0, 0.0, 1.0],
            cell_id=i
        )
        trajectory.add_point(point)

    print(f"轨迹名称: {trajectory.name}")
    print(f"轨迹ID: {trajectory.id}")
    print(f"点数: {trajectory.get_num_points()}")
    print(f"总长度: {trajectory.get_length():.2f}")

    # 测试序列化
    data = trajectory.to_dict()
    print("\n序列化后的数据:")
    print(f"  width: {data['width']}")
    print(f"  fit_level: {data['fit_level']}")
    print(f"  points count: {len(data['points'])}")

    # 测试反序列化
    trajectory2 = Trajectory.from_dict(data)
    print(f"\n反序列化后的轨迹:")
    print(f"  名称: {trajectory2.name}")
    print(f"  点数: {trajectory2.get_num_points()}")
    print(f"  总长度: {trajectory2.get_length():.2f}")

    # 测试重采样
    print("\n原始点数:", trajectory.get_num_points())
    trajectory.resample(10)
    print("重采样后点数:", trajectory.get_num_points())
