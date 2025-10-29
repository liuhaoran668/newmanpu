"""
Ribbon几何体生成器和轨迹渲染器

将轨迹点序列转换为带宽度的Ribbon几何体
"""

import vtk
import numpy as np
from typing import Optional
from ..models.trajectory import Trajectory


class RibbonGeometry:
    """Ribbon几何体生成器"""

    def __init__(self, trajectory: Trajectory):
        """
        初始化Ribbon几何体生成器

        Args:
            trajectory: 轨迹对象
        """
        self.trajectory = trajectory
        self.poly_data = None

    def generate(self) -> Optional[vtk.vtkPolyData]:
        """
        生成Ribbon几何体

        Returns:
            vtkPolyData对象
        """
        if len(self.trajectory.points) < 2:
            return None

        # 确保所有切向量都已计算
        self.trajectory.compute_all_tangents()

        # 创建点和多边形数组
        points = vtk.vtkPoints()
        polys = vtk.vtkCellArray()

        num_points = len(self.trajectory.points)
        half_width = self.trajectory.width / 2.0

        # 为每个轨迹点生成左右两个边缘点
        prev_binormal = None
        for i, traj_point in enumerate(self.trajectory.points):
            # 计算副法向量（binormal）= tangent × normal
            binormal = None
            if traj_point.tangent is not None:
                candidate = np.cross(traj_point.tangent, traj_point.normal)
                # 归一化
                norm = np.linalg.norm(candidate)
                if norm > 1e-10:
                    binormal = candidate / norm

            if binormal is None:
                # 切向量缺失或与法向量接近平行，复用上一次的方向保持连续
                if prev_binormal is not None:
                    binormal = prev_binormal
                else:
                    binormal = np.array([1.0, 0.0, 0.0], dtype=np.float64)

            if prev_binormal is not None:
                # 强制方向连贯，避免左右翻转造成锯齿
                if np.dot(binormal, prev_binormal) < 0.0:
                    binormal = -binormal

            prev_binormal = binormal

            # 计算左右边缘点
            left_point = traj_point.position - half_width * binormal
            right_point = traj_point.position + half_width * binormal

            # 添加点（左右交替）
            points.InsertNextPoint(left_point)
            points.InsertNextPoint(right_point)

        # 生成三角形条带连接左右边缘
        for i in range(num_points - 1):
            # 当前段的四个顶点索引
            # i段: (2*i, 2*i+1, 2*i+2, 2*i+3)
            # 左下 右下 左上 右上
            bl = 2 * i          # bottom left
            br = 2 * i + 1      # bottom right
            tl = 2 * i + 2      # top left
            tr = 2 * i + 3      # top right

            # 第一个三角形 (bl, br, tl)
            triangle1 = vtk.vtkTriangle()
            triangle1.GetPointIds().SetId(0, bl)
            triangle1.GetPointIds().SetId(1, br)
            triangle1.GetPointIds().SetId(2, tl)
            polys.InsertNextCell(triangle1)

            # 第二个三角形 (br, tr, tl)
            triangle2 = vtk.vtkTriangle()
            triangle2.GetPointIds().SetId(0, br)
            triangle2.GetPointIds().SetId(1, tr)
            triangle2.GetPointIds().SetId(2, tl)
            polys.InsertNextCell(triangle2)

        # 创建poly data
        self.poly_data = vtk.vtkPolyData()
        self.poly_data.SetPoints(points)
        self.poly_data.SetPolys(polys)

        # 计算法线
        normals_filter = vtk.vtkPolyDataNormals()
        normals_filter.SetInputData(self.poly_data)
        normals_filter.ComputePointNormalsOn()
        normals_filter.ComputeCellNormalsOn()
        normals_filter.Update()

        self.poly_data = normals_filter.GetOutput()

        return self.poly_data

    def get_poly_data(self) -> Optional[vtk.vtkPolyData]:
        """获取生成的poly data"""
        return self.poly_data


class TrajectoryRenderer:
    """轨迹渲染器"""

    def __init__(self, trajectory: Trajectory):
        """
        初始化轨迹渲染器

        Args:
            trajectory: 轨迹对象
        """
        self.trajectory = trajectory
        self.geometry = RibbonGeometry(trajectory)
        self.actor = None
        self.mapper = None

    def create_actor(self) -> Optional[vtk.vtkActor]:
        """
        创建轨迹的VTK actor

        Returns:
            vtkActor对象
        """
        # 生成几何体
        poly_data = self.geometry.generate()

        if poly_data is None:
            return None

        # 创建mapper
        self.mapper = vtk.vtkPolyDataMapper()
        self.mapper.SetInputData(poly_data)

        # 创建actor
        self.actor = vtk.vtkActor()
        self.actor.SetMapper(self.mapper)

        # 设置材质属性 - 饱满填充效果
        property = self.actor.GetProperty()
        property.SetColor(*self.trajectory.color)

        # 确保使用Surface填充模式（而非线框）
        property.SetRepresentationToSurface()

        # 优化光照参数实现饱满效果
        property.SetSpecular(0.4)       # 镜面反射强度
        property.SetSpecularPower(30)   # 镜面光泽度（更锐利）
        property.SetAmbient(0.3)        # 环境光（增强暗部细节）
        property.SetDiffuse(0.9)        # 漫反射（主要光照）
        property.SetOpacity(1.0)        # 完全不透明（饱满效果）

        # 启用背面剔除以提高性能
        property.BackfaceCullingOff()   # 关闭背面剔除确保双面可见

        return self.actor

    def update(self):
        """更新渲染（在轨迹修改后调用）"""
        if self.mapper is None:
            return

        # 重新生成几何体
        poly_data = self.geometry.generate()

        if poly_data:
            self.mapper.SetInputData(poly_data)
            self.mapper.Update()

    def set_color(self, r: float, g: float, b: float):
        """设置轨迹颜色"""
        self.trajectory.color = (r, g, b)
        if self.actor:
            self.actor.GetProperty().SetColor(r, g, b)

    def set_width(self, width: float):
        """
        设置轨迹宽度并更新渲染

        Args:
            width: 新的宽度值
        """
        self.trajectory.width = width
        self.update()

    def set_opacity(self, opacity: float):
        """设置透明度"""
        if self.actor:
            self.actor.GetProperty().SetOpacity(opacity)

    def get_actor(self) -> Optional[vtk.vtkActor]:
        """获取actor对象"""
        return self.actor


if __name__ == "__main__":
    """测试Ribbon几何体生成"""
    from ..models.trajectory import Trajectory, TrajectoryPoint
    from ..core.scene import Scene

    # 创建测试轨迹（螺旋线）
    trajectory = Trajectory(width=5.0, name="测试螺旋轨迹")

    num_points = 50
    for i in range(num_points):
        t = i / num_points * 4 * np.pi  # 两圈
        x = 50 * np.cos(t)
        y = 50 * np.sin(t)
        z = t * 10

        # 法向量指向圆心
        normal = np.array([-x, -y, 0])
        norm = np.linalg.norm(normal)
        if norm > 1e-10:
            normal = normal / norm
        else:
            normal = np.array([0, 0, 1])

        point = TrajectoryPoint(
            position=[x, y, z],
            normal=normal
        )
        trajectory.add_point(point)

    # 创建场景
    scene = Scene()

    # 创建并添加轨迹renderer
    traj_renderer = TrajectoryRenderer(trajectory)
    actor = traj_renderer.create_actor()

    if actor:
        scene.add_actor(actor, "trajectory")
        print(f"轨迹已添加到场景")
        print(f"点数: {trajectory.get_num_points()}")
        print(f"宽度: {trajectory.width}")

        # 启用坐标轴
        scene.enable_axis()

        # 重置相机
        scene.reset_camera()

        # 启动交互
        print("Ribbon几何体测试 - 显示螺旋轨迹")
        scene.start()
    else:
        print("无法创建轨迹actor")
