"""
3D场景管理器

管理VTK渲染器、相机、光照等场景元素
"""

import vtk
from typing import Optional, Tuple


class Scene:
    """3D场景管理类"""

    def __init__(self, background_color: Tuple[float, float, float] = (0.1, 0.1, 0.15)):
        """
        初始化3D场景

        Args:
            background_color: 背景颜色RGB (0-1范围)
        """
        # 创建渲染器
        self.renderer = vtk.vtkRenderer()
        self.renderer.SetBackground(*background_color)

        # 创建渲染窗口
        self.render_window = vtk.vtkRenderWindow()
        self.render_window.AddRenderer(self.renderer)
        self.render_window.SetSize(1280, 720)
        self.render_window.SetWindowName("STL轨迹编辑器")

        # 创建交互器
        self.interactor = vtk.vtkRenderWindowInteractor()
        self.interactor.SetRenderWindow(self.render_window)

        # 设置交互样式（轨迹球相机控制）
        self.interactor_style = vtk.vtkInteractorStyleTrackballCamera()
        self.interactor.SetInteractorStyle(self.interactor_style)

        # 存储actor的字典
        self.actors = {}

        # 设置光照
        self._setup_lights()

        # 初始化相机
        self.camera = self.renderer.GetActiveCamera()

    def _setup_lights(self):
        """设置场景光照"""
        # 移除默认光照
        self.renderer.RemoveAllLights()

        # 添加环境光
        ambient_light = vtk.vtkLight()
        ambient_light.SetIntensity(0.3)
        ambient_light.SetAmbientColor(1.0, 1.0, 1.0)
        self.renderer.AddLight(ambient_light)

        # 添加主光源（从上方）
        main_light = vtk.vtkLight()
        main_light.SetIntensity(0.7)
        main_light.SetPosition(0, 100, 100)
        main_light.SetFocalPoint(0, 0, 0)
        self.renderer.AddLight(main_light)

        # 添加辅助光源（从侧面）
        fill_light = vtk.vtkLight()
        fill_light.SetIntensity(0.4)
        fill_light.SetPosition(-100, 0, 50)
        fill_light.SetFocalPoint(0, 0, 0)
        self.renderer.AddLight(fill_light)

    def add_actor(self, actor: vtk.vtkActor, name: str = None):
        """
        添加actor到场景

        Args:
            actor: VTK actor对象
            name: actor名称，用于后续引用
        """
        self.renderer.AddActor(actor)

        if name:
            self.actors[name] = actor

    def remove_actor(self, name: str = None, actor: vtk.vtkActor = None):
        """
        从场景中移除actor

        Args:
            name: actor名称
            actor: actor对象（如果没有提供名称）
        """
        if name and name in self.actors:
            self.renderer.RemoveActor(self.actors[name])
            del self.actors[name]
        elif actor:
            self.renderer.RemoveActor(actor)

    def get_actor(self, name: str) -> Optional[vtk.vtkActor]:
        """
        根据名称获取actor

        Args:
            name: actor名称

        Returns:
            vtkActor对象或None
        """
        return self.actors.get(name)

    def reset_camera(self, bounds: Optional[Tuple] = None):
        """
        重置相机以查看整个场景

        Args:
            bounds: 可选的边界框 (xmin, xmax, ymin, ymax, zmin, zmax)
        """
        if bounds:
            self.renderer.ResetCamera(*bounds)
        else:
            self.renderer.ResetCamera()

    def set_camera_position(self, position: Tuple[float, float, float],
                           focal_point: Tuple[float, float, float] = (0, 0, 0),
                           view_up: Tuple[float, float, float] = (0, 0, 1)):
        """
        设置相机位置

        Args:
            position: 相机位置 (x, y, z)
            focal_point: 焦点位置 (x, y, z)
            view_up: 向上方向 (x, y, z)
        """
        self.camera.SetPosition(*position)
        self.camera.SetFocalPoint(*focal_point)
        self.camera.SetViewUp(*view_up)

    def render(self):
        """渲染场景"""
        self.render_window.Render()

    def start(self):
        """启动交互"""
        self.render_window.Render()
        self.interactor.Start()

    def close(self):
        """关闭渲染窗口"""
        self.render_window.Finalize()
        self.interactor.TerminateApp()

    def set_background_color(self, r: float, g: float, b: float):
        """
        设置背景颜色

        Args:
            r, g, b: RGB值 (0-1范围)
        """
        self.renderer.SetBackground(r, g, b)

    def enable_axis(self):
        """启用坐标轴显示"""
        axes = vtk.vtkAxesActor()
        widget = vtk.vtkOrientationMarkerWidget()
        widget.SetOrientationMarker(axes)
        widget.SetInteractor(self.interactor)
        widget.SetViewport(0.0, 0.0, 0.2, 0.2)
        widget.SetEnabled(1)
        widget.InteractiveOn()

    def get_interactor(self) -> vtk.vtkRenderWindowInteractor:
        """
        获取交互器

        Returns:
            vtkRenderWindowInteractor对象
        """
        return self.interactor

    def get_renderer(self) -> vtk.vtkRenderer:
        """
        获取渲染器

        Returns:
            vtkRenderer对象
        """
        return self.renderer

    def get_render_window(self) -> vtk.vtkRenderWindow:
        """
        获取渲染窗口

        Returns:
            vtkRenderWindow对象
        """
        return self.render_window


class MeshActor:
    """网格Actor封装类"""

    def __init__(self, poly_data: vtk.vtkPolyData):
        """
        创建网格actor

        Args:
            poly_data: VTK poly data
        """
        # 创建mapper
        self.mapper = vtk.vtkPolyDataMapper()
        self.mapper.SetInputData(poly_data)

        # 创建actor
        self.actor = vtk.vtkActor()
        self.actor.SetMapper(self.mapper)

        # 设置默认属性
        property = self.actor.GetProperty()
        property.SetColor(0.8, 0.8, 0.9)  # 浅蓝灰色
        property.SetSpecular(0.3)
        property.SetSpecularPower(20)
        property.SetAmbient(0.2)
        property.SetDiffuse(0.8)

    def set_color(self, r: float, g: float, b: float):
        """设置颜色"""
        self.actor.GetProperty().SetColor(r, g, b)

    def set_opacity(self, opacity: float):
        """设置透明度"""
        self.actor.GetProperty().SetOpacity(opacity)

    def set_wireframe(self, enable: bool = True):
        """启用/禁用线框模式"""
        if enable:
            self.actor.GetProperty().SetRepresentationToWireframe()
        else:
            self.actor.GetProperty().SetRepresentationToSurface()

    def get_actor(self) -> vtk.vtkActor:
        """获取VTK actor对象"""
        return self.actor


if __name__ == "__main__":
    """测试场景管理器"""
    # 创建一个简单的球体进行测试
    sphere_source = vtk.vtkSphereSource()
    sphere_source.SetRadius(50)
    sphere_source.Update()

    # 创建场景
    scene = Scene()

    # 创建并添加mesh actor
    mesh_actor = MeshActor(sphere_source.GetOutput())
    scene.add_actor(mesh_actor.get_actor(), "sphere")

    # 启用坐标轴
    scene.enable_axis()

    # 重置相机
    scene.reset_camera()

    # 启动交互
    print("场景管理器测试 - 显示一个球体")
    print("使用鼠标拖拽旋转，滚轮缩放，右键平移")
    scene.start()
