"""
射线投射和表面拾取功能

实现从屏幕坐标到3D空间的射线投射，并计算与网格的交点
"""

import vtk
import numpy as np
from typing import Optional, Tuple, List

from ..utils.mesh_math import interpolate_normal


class SurfacePicker:
    """表面拾取器类"""

    def __init__(self, renderer: vtk.vtkRenderer):
        """
        初始化表面拾取器

        Args:
            renderer: VTK渲染器
        """
        self.renderer = renderer
        self.picker = vtk.vtkCellPicker()
        self.picker.SetTolerance(0.001)  # 设置拾取容差

    def pick(self, screen_x: int, screen_y: int) -> Optional[dict]:
        """
        在屏幕坐标处进行拾取

        Args:
            screen_x: 屏幕X坐标
            screen_y: 屏幕Y坐标

        Returns:
            拾取结果字典，包含：
            - position: 交点的3D坐标 (x, y, z)
            - normal: 交点处的法向量 (nx, ny, nz)
            - cell_id: 三角面ID
            - actor: 被拾取的actor
            如果没有拾取到，返回None
        """
        # 执行拾取
        success = self.picker.Pick(screen_x, screen_y, 0, self.renderer)

        if not success or not self.picker.GetActor():
            return None

        # 获取交点位置
        position = self.picker.GetPickPosition()

        # 获取拾取的actor和poly data
        actor = self.picker.GetActor()
        mapper = actor.GetMapper()
        poly_data = mapper.GetInput()

        # 获取拾取的cell ID
        cell_id = self.picker.GetCellId()

        # 计算交点处的法向量
        normal = self._get_interpolated_normal(poly_data, cell_id, position)

        return {
            'position': position,
            'normal': normal,
            'cell_id': cell_id,
            'actor': actor
        }

    def _get_interpolated_normal(self, poly_data: vtk.vtkPolyData,
                                 cell_id: int,
                                 point: Tuple[float, float, float]) -> Tuple[float, float, float]:
        """
        获取三角面上某点的插值法向量

        Args:
            poly_data: VTK poly data
            cell_id: 三角面ID
            point: 点坐标

        Returns:
            插值后的法向量 (nx, ny, nz)
        """
        normal = interpolate_normal(poly_data, cell_id, point,
                                    default=(0.0, 0.0, 1.0))
        return tuple(normal)


class Raycaster:
    """射线投射器（更底层的实现）"""

    def __init__(self, poly_data: vtk.vtkPolyData):
        """
        初始化射线投射器

        Args:
            poly_data: 目标网格数据
        """
        self.poly_data = poly_data

        # 构建定位器以加速射线-网格相交计算
        self.locator = vtk.vtkCellLocator()
        self.locator.SetDataSet(poly_data)
        self.locator.BuildLocator()

    def cast_ray(self,
                 origin: Tuple[float, float, float],
                 direction: Tuple[float, float, float]) -> List[dict]:
        """
        投射射线并获取所有交点

        Args:
            origin: 射线起点
            direction: 射线方向（会自动归一化）

        Returns:
            交点列表，每个交点包含position和cell_id
        """
        # 归一化方向
        direction = np.array(direction)
        direction = direction / np.linalg.norm(direction)

        # 计算射线的终点（使用一个很大的距离）
        end_point = np.array(origin) + direction * 10000.0

        # 查找交点
        points = vtk.vtkPoints()
        cell_ids = vtk.vtkIdList()

        self.locator.FindCellsAlongLine(
            origin,
            tuple(end_point),
            0.0,  # 容差
            cell_ids
        )

        results = []

        # 对每个相交的cell计算精确交点
        for i in range(cell_ids.GetNumberOfIds()):
            cell_id = cell_ids.GetId(i)

            # 获取cell
            cell = self.poly_data.GetCell(cell_id)

            # 计算射线与三角形的交点
            t = vtk.mutable(0.0)
            x = [0.0, 0.0, 0.0]
            pcoords = [0.0, 0.0, 0.0]
            subId = vtk.mutable(0)

            hit = cell.IntersectWithLine(
                origin,
                tuple(end_point),
                1e-6,
                t,
                x,
                pcoords,
                subId
            )

            if hit:
                results.append({
                    'position': tuple(x),
                    'cell_id': cell_id,
                    'distance': t.get() * np.linalg.norm(end_point - np.array(origin))
                })

        # 按距离排序
        results.sort(key=lambda r: r['distance'])

        return results


if __name__ == "__main__":
    """测试射线投射功能"""
    # 创建一个测试球体
    sphere = vtk.vtkSphereSource()
    sphere.SetRadius(50)
    sphere.SetThetaResolution(30)
    sphere.SetPhiResolution(30)
    sphere.Update()

    # 创建raycaster
    raycaster = Raycaster(sphere.GetOutput())

    # 测试射线投射
    origin = (0, 0, 100)
    direction = (0, 0, -1)

    results = raycaster.cast_ray(origin, direction)

    print(f"射线投射测试:")
    print(f"起点: {origin}")
    print(f"方向: {direction}")
    print(f"找到 {len(results)} 个交点:")

    for i, result in enumerate(results):
        print(f"  交点 {i+1}: 位置={result['position']}, "
              f"cell_id={result['cell_id']}, 距离={result['distance']:.2f}")
