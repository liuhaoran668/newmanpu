"""
STL轨迹编辑器 - 主程序

集成所有功能模块的完整应用程序
"""

import vtk
import sys
import numpy as np
from pathlib import Path

from .loaders.stl_loader import STLLoader
from .core.scene import Scene, MeshActor
from .models.trajectory import Trajectory, TrajectoryPoint
from .algorithms import SurfaceProjector
from .rendering.trajectory_renderer import TrajectoryRenderer
from .rendering.color_palette import ColorPalette, TrajectoryColorManager
from .interactions.surface_picker import SurfacePicker
from .data_io.trajectory_io import TrajectoryIO
from .utils.debug_visualizer import DebugVisualizer


class TrajectoryEditor:
    """轨迹编辑器主类"""

    def __init__(self):
        """初始化编辑器"""
        # 创建场景
        self.scene = Scene(background_color=(0.2, 0.25, 0.3))

        # STL数据
        self.stl_loader = None
        self.stl_poly_data = None
        self.mesh_actor = None
        self.projector: SurfaceProjector | None = None

        # 轨迹数据
        self.trajectories = []
        self.current_trajectory = None
        self.trajectory_renderers = {}
        self.current_renderer: TrajectoryRenderer | None = None
        self._preview_actor_name = "_current_trajectory_preview"

        # 交互状态
        self.is_drawing = False
        self.last_pick_position = None
        self.min_distance = 2.0  # 最小采样距离

        # 表面拾取器
        self.picker = None

        # 参数
        self.default_width = 5.0
        self.default_color = (1.0, 0.6, 0.0)  # 橙色

        # 颜色管理器
        self.color_manager = TrajectoryColorManager()
        self.default_color = self.color_manager.get_current_color()

        # 轨迹选择（用于改变已有轨迹颜色）
        self.selected_trajectory_index = -1

        # 调试可视化器
        self.debug_visualizer: DebugVisualizer | None = None

        # 设置交互
        self._setup_interactions()

    def _setup_interactions(self):
        """设置鼠标交互"""
        interactor = self.scene.get_interactor()

        # 添加键盘事件
        interactor.AddObserver("KeyPressEvent", self._on_key_press)

        # 添加鼠标事件
        interactor.AddObserver("LeftButtonPressEvent", self._on_left_button_press)
        interactor.AddObserver("LeftButtonReleaseEvent", self._on_left_button_release)
        interactor.AddObserver("MouseMoveEvent", self._on_mouse_move)

    def load_stl(self, file_path: str):
        """
        加载STL文件

        Args:
            file_path: STL文件路径
        """
        print(f"正在加载STL文件: {file_path}")

        self.stl_loader = STLLoader()
        self.stl_poly_data = self.stl_loader.load(file_path)

        # 显示统计信息
        stats = self.stl_loader.get_statistics()
        print(f"✓ STL文件加载成功")
        print(f"  顶点数: {stats['num_points']:,}")
        print(f"  三角面数: {stats['num_triangles']:,}")
        print(f"  尺寸: ({stats['dimensions'][0]:.1f}, "
              f"{stats['dimensions'][1]:.1f}, {stats['dimensions'][2]:.1f})")

        # 创建并添加mesh actor
        self.mesh_actor = MeshActor(self.stl_poly_data)
        self.mesh_actor.set_color(0.7, 0.75, 0.8)  # 浅灰蓝色
        self.scene.add_actor(self.mesh_actor.get_actor(), "stl_mesh")

        # 创建表面拾取器
        self.picker = SurfacePicker(self.scene.get_renderer())
        self.projector = SurfaceProjector(self.stl_poly_data,
                                          max_step=self.min_distance)

        # 创建调试可视化器
        self.debug_visualizer = DebugVisualizer(self.scene.get_renderer())

        # 重置相机
        self.scene.reset_camera(self.stl_loader.get_bounds())

        print("✓ STL网格已添加到场景")

    def _on_key_press(self, obj, event):
        """键盘事件处理"""
        interactor = self.scene.get_interactor()
        key = interactor.GetKeySym()

        # 数字键切换颜色（0-9）
        if key.isdigit():
            color_index = int(key)
            self._switch_color(color_index)

        elif key == 'd' or key == 'D':
            # 切换绘制模式
            if not self.is_drawing:
                self._start_drawing()
            else:
                self._stop_drawing()

        elif key == 'c' or key == 'C':
            # 清除当前轨迹
            self._clear_current_trajectory()

        elif key == 'p' or key == 'P':
            # 显示颜色调色板
            self._show_color_palette()

        elif key == 'n' or key == 'N':
            # 循环切换到下一个颜色
            self._cycle_color()

        elif key == 'bracketleft':  # [键
            # 选择上一条轨迹
            self._select_trajectory(-1)

        elif key == 'bracketright':  # ]键
            # 选择下一条轨迹
            self._select_trajectory(1)

        elif key == 'r' or key == 'R':
            # 改变选中轨迹的颜色
            self._change_selected_trajectory_color()

        elif key == 's' or key == 'S':
            # 保存轨迹
            self._save_trajectories()

        elif key == 'l' or key == 'L':
            # 加载轨迹
            self._load_trajectories()

        elif key == 'plus' or key == 'equal':
            # 增加宽度
            self._adjust_width(1.0)

        elif key == 'minus' or key == 'underscore':
            # 减小宽度
            self._adjust_width(-1.0)

        elif key == 'h' or key == 'H' or key == 'question':
            # 显示帮助
            self._show_help()

        elif key == 'q' or key == 'Q':
            # 退出
            self._quit()

        elif key == 'F12':
            # 切换调试可视化
            self._toggle_debug_visualizer()

    def _clear_preview_actor(self):
        """移除当前绘制中的预览轨迹"""
        if self.current_renderer and self.current_renderer.get_actor():
            self.scene.remove_actor(name=self._preview_actor_name)
        self.current_renderer = None

    def _refresh_preview_renderer(self):
        """根据当前轨迹点刷新预览渲染"""
        if self.current_trajectory is None:
            return

        if not self.current_renderer:
            self.current_renderer = TrajectoryRenderer(self.current_trajectory)

        actor = self.current_renderer.get_actor()
        if actor is None:
            actor = self.current_renderer.create_actor()
            if actor:
                self.scene.add_actor(actor, self._preview_actor_name)
        else:
            self.current_renderer.update()

        if actor:
            self.scene.render()

    def _append_projected_point(self,
                                position: np.ndarray,
                                normal: np.ndarray,
                                cell_id: int | None):
        """将拾取结果加入当前轨迹，并保证路径贴合网格"""
        if self.current_trajectory is None:
            return

        point = TrajectoryPoint(
            position=np.array(position, dtype=np.float64),
            normal=np.array(normal, dtype=np.float64),
            cell_id=cell_id
        )

        if self.current_trajectory.get_num_points() == 0:
            self.current_trajectory.add_point(point)
        else:
            if self.projector:
                # 清空之前的调试点
                if self.projector.debug_mode:
                    self.projector.debug_points.clear()

                segment_points = self.projector.generate_segment_points(
                    self.current_trajectory.points[-1],
                    point
                )

                # 可视化调试点
                if self.projector.debug_mode and self.debug_visualizer and self.debug_visualizer.is_enabled():
                    self.debug_visualizer.visualize_sampling_points(self.projector.debug_points, render=False)
                    self.debug_visualizer.print_statistics(self.projector.debug_points)

                if segment_points:
                    for seg_point in segment_points:
                        self.current_trajectory.add_point(seg_point)
                else:
                    self.current_trajectory.add_point(point)
            else:
                self.current_trajectory.add_point(point)

        if self.current_trajectory.get_num_points() > 0:
            self.last_pick_position = self.current_trajectory.points[-1].position

        self._refresh_preview_renderer()

    def _start_drawing(self):
        """开始绘制轨迹"""
        if self.stl_poly_data is None:
            print("⚠ 请先加载STL文件")
            return

        self.is_drawing = True
        self.last_pick_position = None
        self._clear_preview_actor()

        # 创建新轨迹
        self.current_trajectory = Trajectory(
            width=self.default_width,
            color=self.default_color,
            name=f"Trajectory_{len(self.trajectories) + 1}"
        )

        print(f"✏ 开始绘制轨迹 (按D结束)")

    def _stop_drawing(self):
        """停止绘制轨迹"""
        if not self.is_drawing:
            return

        self.is_drawing = False

        if not self.current_trajectory or self.current_trajectory.get_num_points() < 2:
            print("⚠ 轨迹点数不足，已取消")
            self._clear_preview_actor()
            self.current_trajectory = None
            self.last_pick_position = None
            return

        renderer = self.current_renderer or TrajectoryRenderer(self.current_trajectory)
        actor = renderer.get_actor()

        if actor is None:
            actor = renderer.create_actor()
        else:
            renderer.update()

        # 移除预览actor，使用最终命名重新加入
        self.scene.remove_actor(name=self._preview_actor_name)

        if actor:
            traj_name = f"trajectory_{len(self.trajectories) + 1}"
            self.scene.add_actor(actor, traj_name)
            self.scene.render()

        # 保存轨迹与渲染器
        self.trajectories.append(self.current_trajectory)
        self.trajectory_renderers[self.current_trajectory.id] = renderer

        print(f"✓ 轨迹已创建: {self.current_trajectory.get_num_points()} 点, "
              f"长度: {self.current_trajectory.get_length():.2f}")

        self.current_renderer = None
        self.current_trajectory = None
        self.last_pick_position = None

    def _on_left_button_press(self, obj, event):
        """鼠标左键按下"""
        if not self.is_drawing:
            return

        # 获取鼠标位置
        interactor = self.scene.get_interactor()
        x, y = interactor.GetEventPosition()

        # 表面拾取
        result = self.picker.pick(x, y)

        if result:
            position = np.array(result['position'])
            normal = np.array(result['normal'])

            # 添加轨迹点
            self._append_projected_point(
                position=position,
                normal=normal,
                cell_id=result['cell_id']
            )

            print(f"  点 {self.current_trajectory.get_num_points()}: "
                  f"({self.current_trajectory.points[-1].position[0]:.1f}, "
                    f"{self.current_trajectory.points[-1].position[1]:.1f}, "
                    f"{self.current_trajectory.points[-1].position[2]:.1f})")

    def _on_left_button_release(self, obj, event):
        """鼠标左键释放"""
        pass

    def _on_mouse_move(self, obj, event):
        """鼠标移动"""
        if not self.is_drawing:
            return

        interactor = self.scene.get_interactor()

        # 检查左键是否按下
        if not interactor.GetControlKey() and interactor.GetShiftKey():
            # Shift+拖拽绘制
            x, y = interactor.GetEventPosition()
            result = self.picker.pick(x, y)

            if result:
                position = np.array(result['position'])

                # 检查距离
                if self.last_pick_position is not None:
                    distance = np.linalg.norm(position - self.last_pick_position)
                    if distance < self.min_distance:
                        return

                normal = np.array(result['normal'])

                # 添加点
                self._append_projected_point(
                    position=position,
                    normal=normal,
                    cell_id=result['cell_id']
                )

    def _clear_current_trajectory(self):
        """清除当前轨迹"""
        if self.trajectories:
            last_traj = self.trajectories[-1]
            traj_name = f"trajectory_{len(self.trajectories)}"
            self.scene.remove_actor(traj_name)
            self.trajectories.pop()
            del self.trajectory_renderers[last_traj.id]
            self.scene.render()
            print("✓ 已删除最后一条轨迹")
        else:
            print("⚠ 没有轨迹可删除")

    def _adjust_width(self, delta: float):
        """调整轨迹宽度"""
        if not self.trajectories:
            print("⚠ 没有轨迹")
            return

        # 调整最后一条轨迹的宽度
        last_traj = self.trajectories[-1]
        new_width = max(1.0, last_traj.width + delta)
        last_traj.width = new_width

        # 更新渲染
        renderer = self.trajectory_renderers.get(last_traj.id)
        if renderer:
            renderer.set_width(new_width)
            self.scene.render()
            print(f"✓ 轨迹宽度: {new_width:.1f}")

    def _switch_color(self, color_index: int):
        """
        切换当前绘制颜色

        Args:
            color_index: 颜色索引 (0-9)
        """
        self.color_manager.set_color_by_index(color_index)
        self.default_color = self.color_manager.get_current_color()
        color_name = self.color_manager.get_current_color_name()

        # 如果正在绘制，更新当前轨迹颜色
        if self.is_drawing and self.current_trajectory:
            self.current_trajectory.color = self.default_color
            if self.current_renderer:
                self.current_renderer.set_color(*self.default_color)
                self.scene.render()

        print(f"🎨 当前颜色: [{color_index}] {color_name}")

    def _show_color_palette(self):
        """显示颜色调色板"""
        self.color_manager.print_palette()

    def _cycle_color(self):
        """循环切换到下一个颜色"""
        self.color_manager.cycle_color()
        self.default_color = self.color_manager.get_current_color()
        color_name = self.color_manager.get_current_color_name()

        # 如果正在绘制，更新当前轨迹颜色
        if self.is_drawing and self.current_trajectory:
            self.current_trajectory.color = self.default_color
            if self.current_renderer:
                self.current_renderer.set_color(*self.default_color)
                self.scene.render()

        print(f"🎨 切换颜色: {color_name}")

    def _select_trajectory(self, direction: int):
        """
        选择轨迹（用于后续操作如改变颜色）

        Args:
            direction: 1为下一条，-1为上一条
        """
        if not self.trajectories:
            print("⚠ 没有轨迹可选择")
            return

        # 更新选择索引
        if self.selected_trajectory_index < 0:
            self.selected_trajectory_index = len(self.trajectories) - 1
        else:
            self.selected_trajectory_index = (
                self.selected_trajectory_index + direction
            ) % len(self.trajectories)

        selected_traj = self.trajectories[self.selected_trajectory_index]
        color_rgb = tuple(int(c * 255) for c in selected_traj.color)

        print(f"✓ 已选择轨迹 {self.selected_trajectory_index + 1}/{len(self.trajectories)}: "
              f"{selected_traj.name}, 颜色: RGB{color_rgb}")

    def _change_selected_trajectory_color(self):
        """改变选中轨迹的颜色为当前颜色"""
        if not self.trajectories:
            print("⚠ 没有轨迹")
            return

        if self.selected_trajectory_index < 0 or self.selected_trajectory_index >= len(self.trajectories):
            print("⚠ 请先使用 [/] 键选择轨迹")
            return

        # 获取选中的轨迹
        selected_traj = self.trajectories[self.selected_trajectory_index]
        old_color = selected_traj.color

        # 设置新颜色
        new_color = self.color_manager.get_current_color()
        selected_traj.color = new_color

        # 更新渲染
        renderer = self.trajectory_renderers.get(selected_traj.id)
        if renderer:
            renderer.set_color(*new_color)
            self.scene.render()

        old_rgb = tuple(int(c * 255) for c in old_color)
        new_rgb = tuple(int(c * 255) for c in new_color)
        color_name = self.color_manager.get_current_color_name()

        print(f"✓ 轨迹 {self.selected_trajectory_index + 1} 颜色已更改:")
        print(f"  从 RGB{old_rgb} → {color_name} RGB{new_rgb}")

    def _save_trajectories(self):
        """保存轨迹"""
        if not self.trajectories:
            print("⚠ 没有轨迹可保存")
            return

        Path("data").mkdir(exist_ok=True)
        file_path = "data/trajectories.json"

        TrajectoryIO.save_trajectories(self.trajectories, file_path)
        print(f"✓ 已保存 {len(self.trajectories)} 条轨迹到: {file_path}")

    def _load_trajectories(self):
        """加载轨迹"""
        file_path = "data/trajectories.json"

        if not Path(file_path).exists():
            print(f"⚠ 文件不存在: {file_path}")
            return

        loaded_trajectories = TrajectoryIO.load_trajectories(file_path)

        for traj in loaded_trajectories:
            self.trajectories.append(traj)

            # 创建渲染器
            renderer = TrajectoryRenderer(traj)
            actor = renderer.create_actor()

            if actor:
                traj_name = f"trajectory_{len(self.trajectories)}"
                self.scene.add_actor(actor, traj_name)
                self.trajectory_renderers[traj.id] = renderer

        self.scene.render()
        print(f"✓ 已加载 {len(loaded_trajectories)} 条轨迹")

    def _show_help(self):
        """显示帮助信息"""
        help_text = """
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  STL轨迹编辑器 - 快捷键
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
  绘制操作:
  D         - 开始/结束绘制轨迹
  Shift+拖拽 - 连续绘制
  C         - 删除最后一条轨迹

  颜色控制:
  0-9       - 切换绘制颜色 (数字键)
  N         - 循环切换下一个颜色
  P         - 显示颜色调色板
  [         - 选择上一条轨迹
  ]         - 选择下一条轨迹
  R         - 改变选中轨迹的颜色

  调整参数:
  +/-       - 增加/减小轨迹宽度

  文件操作:
  S         - 保存轨迹到 data/trajectories.json
  L         - 加载轨迹

  其他:
  H         - 显示此帮助
  Q         - 退出
  F12       - 切换调试可视化（显示采样点和边界跨越）

  鼠标操作:
  - 左键拖拽: 旋转视图
  - 滚轮:     缩放
  - 右键拖拽: 平移
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  颜色调色板:
  [1] 鲜红  [2] 橙色  [3] 金黄
  [4] 鲜绿  [5] 天蓝  [6] 蓝色
  [7] 紫色  [8] 粉红  [9] 白色  [0] 灰色
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
        """
        print(help_text)

    def _toggle_debug_visualizer(self):
        """切换调试可视化器"""
        if not self.debug_visualizer:
            print("⚠ 调试可视化器未初始化（需要先加载STL）")
            return

        self.debug_visualizer.toggle()

        # 同步更新投影器的调试模式
        if self.projector:
            self.projector.debug_mode = self.debug_visualizer.is_enabled()

        self.scene.render()

    def _quit(self):
        """退出应用"""
        print("再见！")
        self.scene.close()

    def run(self):
        """运行编辑器"""
        # 启用坐标轴
        self.scene.enable_axis()

        # 显示帮助
        self._show_help()

        # 启动交互
        self.scene.start()


def main():
    """主函数"""
    print("=" * 50)
    print("  STL轨迹编辑器")
    print("=" * 50)

    # 创建编辑器
    editor = TrajectoryEditor()

    # 加载STL文件（如果提供了命令行参数）
    if len(sys.argv) > 1:
        stl_file = sys.argv[1]
        try:
            editor.load_stl(stl_file)
        except Exception as e:
            print(f"✗ 加载STL文件失败: {e}")
            return 1
    else:
        print("\n用法: python main.py <stl文件路径>")
        print("或者运行后使用L键加载轨迹\n")
        return 1

    # 运行编辑器
    editor.run()

    return 0


if __name__ == "__main__":
    sys.exit(main())
