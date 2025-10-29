"""
表面投影与轨迹插值工具

负责将空间线段按照网格表面进行投影与细分，使轨迹在渲染时能够紧贴模型。
"""

from typing import List, Optional, Sequence, TYPE_CHECKING, Dict, Any

import numpy as np
import vtk

from ..utils.mesh_math import interpolate_normal

if TYPE_CHECKING:
    from ..models.trajectory import TrajectoryPoint


class SurfaceProjector:
    """基于vtkCellLocator的网格表面投影器。"""

    def __init__(self,
                 poly_data: Optional[vtk.vtkPolyData],
                 max_step: float = 2.0,
                 debug_mode: bool = False):
        """
        Args:
            poly_data: 目标网格数据
            max_step: 每段插值的最大欧氏距离，用于控制细分密度
            debug_mode: 是否启用调试模式（记录采样点信息）
        """
        self.poly_data = None
        self.locator: Optional[vtk.vtkCellLocator] = None
        self.max_step = max(1e-3, float(max_step))
        self.debug_mode = debug_mode
        self.debug_points: List[dict] = []  # 调试信息：采样点列表
        if poly_data is not None:
            self.set_poly_data(poly_data)

    def set_poly_data(self, poly_data: vtk.vtkPolyData):
        """
        更新目标网格并重建定位器。

        Args:
            poly_data: 新的网格数据
        """
        self.poly_data = poly_data
        self.locator = vtk.vtkCellLocator()
        self.locator.SetDataSet(self.poly_data)
        self.locator.BuildLocator()

    def project_point(self, point: Sequence[float]) -> Optional[tuple]:
        """
        将空间点投影到表面最近点。

        Args:
            point: 原始空间点

        Returns:
            (投影点坐标, 法向量, cell_id)，若未初始化网格则返回None
        """
        if self.locator is None or self.poly_data is None:
            return None

        query = np.asarray(point, dtype=np.float64)
        closest = [0.0, 0.0, 0.0]
        cell_id = vtk.mutable(0)
        sub_id = vtk.mutable(0)
        dist2 = vtk.mutable(0.0)

        self.locator.FindClosestPoint(tuple(query),
                                       closest,
                                       cell_id,
                                       sub_id,
                                       dist2)

        normal = interpolate_normal(self.poly_data,
                                    cell_id.get(),
                                    closest)

        return np.asarray(closest, dtype=np.float64), normal, int(cell_id.get())

    def detect_cell_crossing(self, p1: 'TrajectoryPoint', p2: 'TrajectoryPoint') -> bool:
        """
        检测两点之间是否跨越三角面边界

        Args:
            p1: 起点
            p2: 终点

        Returns:
            True 如果跨越边界
        """
        if p1.cell_id is None or p2.cell_id is None:
            return False

        return p1.cell_id != p2.cell_id

    def refine_segment_crossing(self,
                                p1: 'TrajectoryPoint',
                                p2: 'TrajectoryPoint',
                                depth: int = 0,
                                max_depth: int = 5) -> List['TrajectoryPoint']:
        """
        递归细化跨越边界的线段

        Args:
            p1: 起点
            p2: 终点
            depth: 当前递归深度
            max_depth: 最大递归深度（推荐2-3，性能优先使用2）

        Returns:
            细化后的点序列（不包含起点，包含终点）
        """
        from ..models.trajectory import TrajectoryPoint

        # 终止条件1：达到最大深度
        if depth >= max_depth:
            return [p2]

        # 终止条件2：距离过小
        distance = np.linalg.norm(p2.position - p1.position)
        min_tolerance = self.max_step * 0.1  # 最小细分阈值
        if distance < min_tolerance:
            return [p2]

        # 终止条件3：不跨越边界（正常情况）
        if not self.detect_cell_crossing(p1, p2):
            return [p2]

        # 需要细化！计算中点
        mid_pos_3d = 0.5 * (p1.position + p2.position)
        projected = self.project_point(mid_pos_3d)

        if projected is None:
            # 投影失败，降级处理
            return [p2]

        mid_point = TrajectoryPoint(
            position=projected[0],
            normal=projected[1],
            cell_id=projected[2]
        )

        # 记录调试信息
        if self.debug_mode:
            self.debug_points.append({
                'position': mid_point.position.copy(),
                'cell_id': mid_point.cell_id,
                'is_crossing': True,  # 这是细化产生的点
                'is_failed': False
            })

        # 递归细化两段
        try:
            left_points = self.refine_segment_crossing(p1, mid_point, depth + 1, max_depth)
            right_points = self.refine_segment_crossing(mid_point, p2, depth + 1, max_depth)
            return left_points + right_points
        except RecursionError:
            # 递归深度超限，降级处理
            return [p2]

    def generate_segment_points(self,
                                start: 'TrajectoryPoint',
                                end: 'TrajectoryPoint') -> List['TrajectoryPoint']:
        """
        在起止轨迹点之间生成投影后的细分点（带边界感知的自适应插值）

        Args:
            start: 起点
            end: 终点

        Returns:
            中间点列表（包含终点，不包含起点）；若无法生成则返回空列表
        """
        if self.locator is None or self.poly_data is None:
            return [end]

        start_pos = np.asarray(start.position, dtype=np.float64)
        end_pos = np.asarray(end.position, dtype=np.float64)

        chord = end_pos - start_pos
        length = np.linalg.norm(chord)
        if length < 1e-8:
            return []

        # 初步分段（基于固定步长）
        num_segments = max(1, int(np.ceil(length / self.max_step)))
        from ..models.trajectory import TrajectoryPoint  # 延迟导入避免循环依赖

        points: List[TrajectoryPoint] = []
        prev_point = start

        for idx in range(1, num_segments + 1):
            t = idx / num_segments
            candidate = (1.0 - t) * start_pos + t * end_pos
            projected = self.project_point(candidate)

            if projected is None:
                # Locator未初始化时，退化为原始直线插值
                interp_pos = candidate
                normal = np.asarray(end.normal, dtype=np.float64) if end.normal is not None else np.array([0.0, 0.0, 1.0])
                cell_id = end.cell_id if end.cell_id is not None else -1
                is_failed = True
            else:
                interp_pos, normal, cell_id = projected
                is_failed = False

            # 终点优先使用拾取到的法线和cell_id，以保持一致性
            if idx == num_segments:
                if end.normal is not None:
                    normal = np.asarray(end.normal, dtype=np.float64)
                if end.cell_id is not None:
                    cell_id = int(end.cell_id)

            current_point = TrajectoryPoint(
                position=interp_pos,
                normal=normal,
                cell_id=cell_id
            )

            # 检测边界跨越
            is_crossing = self.detect_cell_crossing(prev_point, current_point)

            # 调试模式：记录初步采样点
            if self.debug_mode:
                self.debug_points.append({
                    'position': interp_pos.copy(),
                    'cell_id': cell_id,
                    'is_crossing': is_crossing,
                    'is_failed': is_failed
                })

            # 边界感知：如果检测到跨越，进行细化
            if is_crossing:
                # 递归细化该段
                refined_points = self.refine_segment_crossing(prev_point, current_point)
                points.extend(refined_points)
            else:
                # 正常添加
                points.append(current_point)

            # 更新prev_point为最后添加的点
            prev_point = points[-1] if points else current_point

        # 确保终点使用正确的法线和 cell_id
        if points and end.normal is not None:
            points[-1].normal = np.asarray(end.normal, dtype=np.float64)
        if points and end.cell_id is not None:
            points[-1].cell_id = int(end.cell_id)

        return points
