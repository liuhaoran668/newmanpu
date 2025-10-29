"""
STL文件加载器

支持Binary和ASCII格式的STL文件加载
"""

import vtk
import os
from typing import Optional, Tuple
import numpy as np


class STLLoader:
    """STL文件加载器类"""

    def __init__(self):
        """初始化STL加载器"""
        self.reader = None
        self.poly_data = None
        self.file_path = None

    def load(self, file_path: str) -> vtk.vtkPolyData:
        """
        加载STL文件

        Args:
            file_path: STL文件路径

        Returns:
            vtkPolyData: 加载的网格数据

        Raises:
            FileNotFoundError: 文件不存在
            ValueError: 文件格式不正确
        """
        # 验证文件存在
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"STL文件不存在: {file_path}")

        # 验证文件扩展名
        if not file_path.lower().endswith('.stl'):
            raise ValueError(f"不是有效的STL文件: {file_path}")

        # 使用VTK的STL读取器
        self.reader = vtk.vtkSTLReader()
        self.reader.SetFileName(file_path)
        self.reader.Update()

        # 获取poly data
        self.poly_data = self.reader.GetOutput()
        self.file_path = file_path

        # 验证加载的数据
        if self.poly_data.GetNumberOfPoints() == 0:
            raise ValueError(f"STL文件为空或格式错误: {file_path}")

        # 计算法线（如果没有）
        self._compute_normals()

        return self.poly_data

    def _compute_normals(self):
        """计算网格的法线向量"""
        if self.poly_data is None:
            return

        # 使用VTK的法线过滤器
        normals = vtk.vtkPolyDataNormals()
        normals.SetInputData(self.poly_data)
        normals.ComputePointNormalsOn()
        normals.ComputeCellNormalsOn()
        normals.SplittingOff()  # 保持网格连续性
        normals.ConsistencyOn()  # 确保法线方向一致
        normals.AutoOrientNormalsOn()  # 自动调整法线方向
        normals.Update()

        self.poly_data = normals.GetOutput()

    def get_bounds(self) -> Tuple[float, float, float, float, float, float]:
        """
        获取网格的边界框

        Returns:
            (xmin, xmax, ymin, ymax, zmin, zmax)
        """
        if self.poly_data is None:
            raise RuntimeError("尚未加载STL文件")

        return self.poly_data.GetBounds()

    def get_center(self) -> Tuple[float, float, float]:
        """
        获取网格的中心点

        Returns:
            (x, y, z)
        """
        if self.poly_data is None:
            raise RuntimeError("尚未加载STL文件")

        bounds = self.get_bounds()
        center = (
            (bounds[0] + bounds[1]) / 2.0,
            (bounds[2] + bounds[3]) / 2.0,
            (bounds[4] + bounds[5]) / 2.0
        )
        return center

    def get_statistics(self) -> dict:
        """
        获取网格的统计信息

        Returns:
            包含点数、面数、边界等信息的字典
        """
        if self.poly_data is None:
            raise RuntimeError("尚未加载STL文件")

        bounds = self.get_bounds()
        center = self.get_center()

        stats = {
            'file_path': self.file_path,
            'num_points': self.poly_data.GetNumberOfPoints(),
            'num_cells': self.poly_data.GetNumberOfCells(),
            'num_triangles': self.poly_data.GetNumberOfCells(),  # STL只包含三角形
            'bounds': {
                'x': (bounds[0], bounds[1]),
                'y': (bounds[2], bounds[3]),
                'z': (bounds[4], bounds[5])
            },
            'center': center,
            'dimensions': (
                bounds[1] - bounds[0],
                bounds[3] - bounds[2],
                bounds[5] - bounds[4]
            )
        }

        return stats

    def get_poly_data(self) -> Optional[vtk.vtkPolyData]:
        """
        获取加载的poly data

        Returns:
            vtkPolyData对象，如果尚未加载则返回None
        """
        return self.poly_data


if __name__ == "__main__":
    """测试STL加载器"""
    import sys

    if len(sys.argv) > 1:
        loader = STLLoader()
        try:
            poly_data = loader.load(sys.argv[1])
            stats = loader.get_statistics()

            print("STL文件加载成功！")
            print(f"文件路径: {stats['file_path']}")
            print(f"顶点数: {stats['num_points']}")
            print(f"三角面数: {stats['num_triangles']}")
            print(f"中心点: {stats['center']}")
            print(f"尺寸: {stats['dimensions']}")

        except Exception as e:
            print(f"错误: {e}")
            sys.exit(1)
    else:
        print("用法: python stl_loader.py <stl文件路径>")
