"""
轨迹数据的JSON序列化和导入导出功能
"""

import json
from typing import List
from pathlib import Path
from ..models.trajectory import Trajectory


class TrajectoryIO:
    """轨迹数据导入导出类"""

    @staticmethod
    def save_trajectory(trajectory: Trajectory, file_path: str):
        """
        保存轨迹到JSON文件

        Args:
            trajectory: 轨迹对象
            file_path: 文件路径
        """
        data = {
            'version': '1.0',
            'trajectory': trajectory.to_dict()
        }

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def load_trajectory(file_path: str) -> Trajectory:
        """
        从JSON文件加载轨迹

        Args:
            file_path: 文件路径

        Returns:
            Trajectory对象
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        # 检查版本
        version = data.get('version', '1.0')

        # 从字典创建轨迹
        trajectory = Trajectory.from_dict(data['trajectory'])

        return trajectory

    @staticmethod
    def save_trajectories(trajectories: List[Trajectory], file_path: str):
        """
        保存多条轨迹到JSON文件

        Args:
            trajectories: 轨迹对象列表
            file_path: 文件路径
        """
        data = {
            'version': '1.0',
            'trajectories': [t.to_dict() for t in trajectories]
        }

        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)

    @staticmethod
    def load_trajectories(file_path: str) -> List[Trajectory]:
        """
        从JSON文件加载多条轨迹

        Args:
            file_path: 文件路径

        Returns:
            Trajectory对象列表
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        trajectories = []

        # 尝试加载单个轨迹或多个轨迹
        if 'trajectory' in data:
            # 单个轨迹
            trajectories.append(Trajectory.from_dict(data['trajectory']))
        elif 'trajectories' in data:
            # 多个轨迹
            for traj_data in data['trajectories']:
                trajectories.append(Trajectory.from_dict(traj_data))

        return trajectories


if __name__ == "__main__":
    """测试轨迹IO"""
    from ..models.trajectory import Trajectory, TrajectoryPoint
    import numpy as np

    # 创建测试轨迹
    trajectory = Trajectory(width=8.0, name="测试轨迹IO")

    for i in range(10):
        point = TrajectoryPoint(
            position=[i * 5.0, np.sin(i) * 10.0, 0.0],
            normal=[0.0, 0.0, 1.0]
        )
        trajectory.add_point(point)

    print(f"原始轨迹: {trajectory.name}, 点数: {trajectory.get_num_points()}")

    # 保存
    output_file = "data/test_trajectory.json"
    Path("data").mkdir(exist_ok=True)

    TrajectoryIO.save_trajectory(trajectory, output_file)
    print(f"已保存到: {output_file}")

    # 加载
    loaded_trajectory = TrajectoryIO.load_trajectory(output_file)
    print(f"加载的轨迹: {loaded_trajectory.name}, "
          f"点数: {loaded_trajectory.get_num_points()}")

    # 测试多轨迹保存
    trajectory2 = Trajectory(width=10.0, name="第二条轨迹")
    for i in range(5):
        point = TrajectoryPoint(
            position=[i * 10.0, 0.0, i * 5.0],
            normal=[0.0, 1.0, 0.0]
        )
        trajectory2.add_point(point)

    TrajectoryIO.save_trajectories([trajectory, trajectory2], "data/multiple_trajectories.json")
    print("已保存多条轨迹")

    # 加载多轨迹
    loaded_trajectories = TrajectoryIO.load_trajectories("data/multiple_trajectories.json")
    print(f"加载了 {len(loaded_trajectories)} 条轨迹")
    for t in loaded_trajectories:
        print(f"  - {t.name}: {t.get_num_points()} 点")
