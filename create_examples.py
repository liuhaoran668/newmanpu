"""
生成示例STL文件用于测试
"""

import vtk
import numpy as np


def create_example_sphere(filename="examples/sphere.stl", radius=50, resolution=50):
    """创建球体STL"""
    sphere = vtk.vtkSphereSource()
    sphere.SetRadius(radius)
    sphere.SetThetaResolution(resolution)
    sphere.SetPhiResolution(resolution)
    sphere.Update()

    writer = vtk.vtkSTLWriter()
    writer.SetFileName(filename)
    writer.SetInputData(sphere.GetOutput())
    writer.Write()

    print(f"✓ 已创建球体STL: {filename}")


def create_example_cylinder(filename="examples/cylinder.stl", radius=30, height=100):
    """创建圆柱体STL"""
    cylinder = vtk.vtkCylinderSource()
    cylinder.SetRadius(radius)
    cylinder.SetHeight(height)
    cylinder.SetResolution(50)
    cylinder.Update()

    writer = vtk.vtkSTLWriter()
    writer.SetFileName(filename)
    writer.SetInputData(cylinder.GetOutput())
    writer.Write()

    print(f"✓ 已创建圆柱体STL: {filename}")


def create_example_torus(filename="examples/torus.stl", radius1=50, radius2=15):
    """创建圆环STL"""
    # 创建圆环参数曲面
    torus = vtk.vtkParametricTorus()
    torus.SetRingRadius(radius1)
    torus.SetCrossSectionRadius(radius2)

    source = vtk.vtkParametricFunctionSource()
    source.SetParametricFunction(torus)
    source.SetUResolution(50)
    source.SetVResolution(50)
    source.Update()

    # 转换为三角网格
    triangulate = vtk.vtkTriangleFilter()
    triangulate.SetInputData(source.GetOutput())
    triangulate.Update()

    writer = vtk.vtkSTLWriter()
    writer.SetFileName(filename)
    writer.SetInputData(triangulate.GetOutput())
    writer.Write()

    print(f"✓ 已创建圆环STL: {filename}")


def create_example_plane(filename="examples/plane.stl", size=100):
    """创建平面STL（用于简单测试）"""
    plane = vtk.vtkPlaneSource()
    plane.SetXResolution(20)
    plane.SetYResolution(20)
    plane.SetOrigin(-size/2, -size/2, 0)
    plane.SetPoint1(size/2, -size/2, 0)
    plane.SetPoint2(-size/2, size/2, 0)
    plane.Update()

    writer = vtk.vtkSTLWriter()
    writer.SetFileName(filename)
    writer.SetInputData(plane.GetOutput())
    writer.Write()

    print(f"✓ 已创建平面STL: {filename}")


if __name__ == "__main__":
    import os

    # 创建examples目录
    os.makedirs("examples", exist_ok=True)

    print("正在生成示例STL文件...")
    print()

    create_example_sphere()
    create_example_cylinder()
    create_example_torus()
    create_example_plane()

    print()
    print("✓ 所有示例STL文件已生成在 examples/ 目录")
    print()
    print("使用示例:")
    print("  python src/main.py examples/sphere.stl")
    print("  python src/main.py examples/torus.stl")
