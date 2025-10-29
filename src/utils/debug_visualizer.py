"""
调试可视化工具

用于可视化轨迹采样点、三角面边界和投影路径，帮助诊断轨迹连续性问题
"""

from typing import List, Optional
import numpy as np
import vtk


class DebugVisualizer:
    """调试可视化器，用于显示采样点和边界信息"""

    def __init__(self, renderer: vtk.vtkRenderer):
        """
        初始化调试可视化器

        Args:
            renderer: VTK渲染器
        """
        self.renderer = renderer
        self.debug_actors = []  # 存储所有调试actor
        self.enabled = False

        # 颜色定义
        self.COLOR_NORMAL = (0.0, 1.0, 0.0)  # 绿色：正常采样点
        self.COLOR_CROSSING = (1.0, 0.0, 0.0)  # 红色：跨越边界的点
        self.COLOR_FAILED = (1.0, 1.0, 0.0)  # 黄色：投影失败点

        # 点大小
        self.POINT_RADIUS = 0.5

    def enable(self):
        """启用调试可视化"""
        self.enabled = True
        print("🔍 调试可视化已启用")

    def disable(self):
        """禁用调试可视化"""
        self.enabled = False
        self.clear()
        print("🔍 调试可视化已禁用")

    def toggle(self):
        """切换调试可视化状态"""
        if self.enabled:
            self.disable()
        else:
            self.enable()

    def is_enabled(self) -> bool:
        """检查是否启用"""
        return self.enabled

    def clear(self):
        """清除所有调试可视化"""
        for actor in self.debug_actors:
            self.renderer.RemoveActor(actor)
        self.debug_actors.clear()

    def visualize_sampling_points(self,
                                   points: List[dict],
                                   render: bool = True):
        """
        可视化采样点序列

        Args:
            points: 采样点信息列表，每个元素为字典:
                    {
                        'position': np.ndarray,  # 3D坐标
                        'cell_id': int,          # 所属三角面ID
                        'is_crossing': bool,     # 是否跨越边界
                        'is_failed': bool        # 是否投影失败
                    }
            render: 是否立即渲染
        """
        if not self.enabled or not points:
            return

        for point_info in points:
            position = point_info['position']
            is_crossing = point_info.get('is_crossing', False)
            is_failed = point_info.get('is_failed', False)

            # 选择颜色
            if is_failed:
                color = self.COLOR_FAILED
            elif is_crossing:
                color = self.COLOR_CROSSING
            else:
                color = self.COLOR_NORMAL

            # 创建小球标记
            actor = self._create_sphere_marker(position, color, self.POINT_RADIUS)
            self.debug_actors.append(actor)
            self.renderer.AddActor(actor)

        if render:
            self.renderer.GetRenderWindow().Render()

    def visualize_segment(self,
                         start_pos: np.ndarray,
                         end_pos: np.ndarray,
                         start_cell: Optional[int],
                         end_cell: Optional[int],
                         render: bool = True):
        """
        可视化一段轨迹，并标记是否跨越边界

        Args:
            start_pos: 起点坐标
            end_pos: 终点坐标
            start_cell: 起点所属三角面ID
            end_cell: 终点所属三角面ID
            render: 是否立即渲染
        """
        if not self.enabled:
            return

        # 检测跨越
        is_crossing = (start_cell is not None and
                      end_cell is not None and
                      start_cell != end_cell)

        # 创建连线
        color = self.COLOR_CROSSING if is_crossing else self.COLOR_NORMAL
        line_actor = self._create_line(start_pos, end_pos, color, width=3.0)

        self.debug_actors.append(line_actor)
        self.renderer.AddActor(line_actor)

        if render:
            self.renderer.GetRenderWindow().Render()

    def _create_sphere_marker(self,
                             position: np.ndarray,
                             color: tuple,
                             radius: float) -> vtk.vtkActor:
        """
        创建球形标记

        Args:
            position: 球心位置
            color: RGB颜色 (0-1)
            radius: 半径

        Returns:
            球形actor
        """
        # 创建球体源
        sphere = vtk.vtkSphereSource()
        sphere.SetCenter(position[0], position[1], position[2])
        sphere.SetRadius(radius)
        sphere.SetPhiResolution(16)
        sphere.SetThetaResolution(16)

        # 创建mapper
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputConnection(sphere.GetOutputPort())

        # 创建actor
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(color[0], color[1], color[2])
        actor.GetProperty().SetOpacity(0.8)

        return actor

    def _create_line(self,
                    start: np.ndarray,
                    end: np.ndarray,
                    color: tuple,
                    width: float = 2.0) -> vtk.vtkActor:
        """
        创建线段

        Args:
            start: 起点坐标
            end: 终点坐标
            color: RGB颜色 (0-1)
            width: 线宽

        Returns:
            线段actor
        """
        # 创建点
        points = vtk.vtkPoints()
        points.InsertNextPoint(start[0], start[1], start[2])
        points.InsertNextPoint(end[0], end[1], end[2])

        # 创建线
        line = vtk.vtkLine()
        line.GetPointIds().SetId(0, 0)
        line.GetPointIds().SetId(1, 1)

        # 创建单元数组
        cells = vtk.vtkCellArray()
        cells.InsertNextCell(line)

        # 创建PolyData
        poly_data = vtk.vtkPolyData()
        poly_data.SetPoints(points)
        poly_data.SetLines(cells)

        # 创建mapper
        mapper = vtk.vtkPolyDataMapper()
        mapper.SetInputData(poly_data)

        # 创建actor
        actor = vtk.vtkActor()
        actor.SetMapper(mapper)
        actor.GetProperty().SetColor(color[0], color[1], color[2])
        actor.GetProperty().SetLineWidth(width)
        actor.GetProperty().SetOpacity(0.6)

        return actor

    def print_statistics(self, points: List[dict]):
        """
        打印采样点统计信息

        Args:
            points: 采样点信息列表
        """
        if not points:
            return

        total = len(points)
        crossing_count = sum(1 for p in points if p.get('is_crossing', False))
        failed_count = sum(1 for p in points if p.get('is_failed', False))

        print(f"📊 采样点统计:")
        print(f"  总点数: {total}")
        print(f"  跨越边界: {crossing_count} ({crossing_count/total*100:.1f}%)")
        print(f"  投影失败: {failed_count} ({failed_count/total*100:.1f}%)")

        # 计算最大连续跨越
        max_consecutive = 0
        current_consecutive = 0
        for p in points:
            if p.get('is_crossing', False):
                current_consecutive += 1
                max_consecutive = max(max_consecutive, current_consecutive)
            else:
                current_consecutive = 0

        if max_consecutive > 0:
            print(f"  最大连续跨越: {max_consecutive} 点")
