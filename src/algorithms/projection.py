"""
表面投影与轨迹插值工具

负责将空间线段按照网格表面进行投影与细分，使轨迹在渲染时能够紧贴模型。
"""

from typing import List, Optional, Sequence, TYPE_CHECKING

import numpy as np
import vtk

from ..utils.mesh_math import interpolate_normal

if TYPE_CHECKING:
    from ..models.trajectory import TrajectoryPoint


class SurfaceProjector:
    """基于vtkCellLocator的网格表面投影器。"""

    def __init__(self,
                 poly_data: Optional[vtk.vtkPolyData],
                 max_step: float = 2.0):
        """
        Args:
            poly_data: 目标网格数据
            max_step: 每段插值的最大欧氏距离，用于控制细分密度
        """
        self.poly_data = None
        self.locator: Optional[vtk.vtkCellLocator] = None
        self.max_step = max(1e-3, float(max_step))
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

    def generate_segment_points(self,
                                start: 'TrajectoryPoint',
                                end: 'TrajectoryPoint') -> List['TrajectoryPoint']:
        """
        在起止轨迹点之间生成投影后的细分点。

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

        num_segments = max(1, int(np.ceil(length / self.max_step)))
        from ..models.trajectory import TrajectoryPoint  # 延迟导入避免循环依赖

        points: List[TrajectoryPoint] = []

        for idx in range(1, num_segments + 1):
            t = idx / num_segments
            candidate = (1.0 - t) * start_pos + t * end_pos
            projected = self.project_point(candidate)

            if projected is None:
                # Locator未初始化时，退化为原始直线插值
                interp_pos = candidate
                normal = np.asarray(end.normal, dtype=np.float64) if end.normal is not None else np.array([0.0, 0.0, 1.0])
                cell_id = end.cell_id if end.cell_id is not None else -1
            else:
                interp_pos, normal, cell_id = projected

            # 终点优先使用拾取到的法线和cell_id，以保持一致性
            if idx == num_segments:
                if end.normal is not None:
                    normal = np.asarray(end.normal, dtype=np.float64)
                if end.cell_id is not None:
                    cell_id = int(end.cell_id)

            points.append(TrajectoryPoint(
                position=interp_pos,
                normal=normal,
                cell_id=cell_id
            ))

        return points
