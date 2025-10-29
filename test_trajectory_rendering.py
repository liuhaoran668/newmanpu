#!/usr/bin/env python3
"""
轨迹渲染器测试脚本 - 饱满填充效果和颜色管理

测试以下功能：
1. 饱满的轨迹渲染（完全不透明，优化光照）
2. 颜色调色板切换
3. 多轨迹不同颜色显示
"""

import sys
import numpy as np
from pathlib import Path

# 添加src目录到路径
src_path = Path(__file__).parent
sys.path.insert(0, str(src_path))

from src.core.scene import Scene
from src.models.trajectory import Trajectory, TrajectoryPoint
from src.rendering.trajectory_renderer import TrajectoryRenderer
from src.rendering.color_palette import ColorPalette, TrajectoryColorManager


def create_spiral_trajectory(
    name: str,
    radius: float,
    height: float,
    num_points: int,
    color: tuple
) -> Trajectory:
    """
    创建螺旋线轨迹

    Args:
        name: 轨迹名称
        radius: 半径
        height: 高度
        num_points: 点数
        color: RGB颜色

    Returns:
        Trajectory对象
    """
    trajectory = Trajectory(width=5.0, name=name, color=color)

    for i in range(num_points):
        t = i / num_points * 4 * np.pi  # 两圈
        x = radius * np.cos(t)
        y = radius * np.sin(t)
        z = t * height / (4 * np.pi)

        # 法向量指向圆心
        normal = np.array([-x, -y, 0])
        norm = np.linalg.norm(normal)
        if norm > 1e-10:
            normal = normal / norm
        else:
            normal = np.array([0, 0, 1])

        point = TrajectoryPoint(
            position=np.array([x, y, z]),
            normal=normal
        )
        trajectory.add_point(point)

    return trajectory


def create_circular_trajectory(
    name: str,
    radius: float,
    z_height: float,
    num_points: int,
    color: tuple
) -> Trajectory:
    """
    创建圆形轨迹

    Args:
        name: 轨迹名称
        radius: 半径
        z_height: Z轴高度
        num_points: 点数
        color: RGB颜色

    Returns:
        Trajectory对象
    """
    trajectory = Trajectory(width=6.0, name=name, color=color)

    for i in range(num_points):
        t = i / num_points * 2 * np.pi
        x = radius * np.cos(t)
        y = radius * np.sin(t)
        z = z_height

        # 法向量向上
        normal = np.array([0, 0, 1])

        point = TrajectoryPoint(
            position=np.array([x, y, z]),
            normal=normal
        )
        trajectory.add_point(point)

    return trajectory


def create_wavy_trajectory(
    name: str,
    length: float,
    amplitude: float,
    num_points: int,
    color: tuple
) -> Trajectory:
    """
    创建波浪线轨迹

    Args:
        name: 轨迹名称
        length: 长度
        amplitude: 振幅
        num_points: 点数
        color: RGB颜色

    Returns:
        Trajectory对象
    """
    trajectory = Trajectory(width=4.0, name=name, color=color)

    for i in range(num_points):
        t = i / num_points
        x = t * length - length / 2
        y = amplitude * np.sin(t * 4 * np.pi)
        z = 0

        # 法向量向上
        normal = np.array([0, 0, 1])

        point = TrajectoryPoint(
            position=np.array([x, y, z]),
            normal=normal
        )
        trajectory.add_point(point)

    return trajectory


def test_filled_trajectory_rendering():
    """测试饱满的轨迹渲染效果"""

    print("="*60)
    print("  轨迹渲染测试 - 饱满填充效果 + 颜色管理")
    print("="*60)

    # 创建颜色管理器
    color_mgr = TrajectoryColorManager()
    color_mgr.print_palette()

    # 创建场景
    scene = Scene(background_color=(0.15, 0.15, 0.2))

    # 创建多个不同颜色的轨迹
    trajectories = []

    # 轨迹1: 螺旋线 - 鲜红色
    print("\n创建轨迹 1: 螺旋线 - 鲜红色")
    traj1 = create_spiral_trajectory(
        name="螺旋线-红色",
        radius=30,
        height=40,
        num_points=60,
        color=ColorPalette.get_color(1)  # 鲜红
    )
    trajectories.append(traj1)

    # 轨迹2: 圆形 - 鲜绿色
    print("创建轨迹 2: 圆形 - 鲜绿色")
    traj2 = create_circular_trajectory(
        name="圆形-绿色",
        radius=40,
        z_height=20,
        num_points=50,
        color=ColorPalette.get_color(4)  # 鲜绿
    )
    trajectories.append(traj2)

    # 轨迹3: 波浪线 - 蓝色
    print("创建轨迹 3: 波浪线 - 蓝色")
    traj3 = create_wavy_trajectory(
        name="波浪线-蓝色",
        length=80,
        amplitude=15,
        num_points=80,
        color=ColorPalette.get_color(6)  # 蓝色
    )
    trajectories.append(traj3)

    # 轨迹4: 小螺旋 - 紫色
    print("创建轨迹 4: 小螺旋 - 紫色")
    traj4 = create_spiral_trajectory(
        name="小螺旋-紫色",
        radius=15,
        height=30,
        num_points=40,
        color=ColorPalette.get_color(7)  # 紫色
    )
    trajectories.append(traj4)

    # 轨迹5: 高圆 - 金黄色
    print("创建轨迹 5: 高圆 - 金黄色")
    traj5 = create_circular_trajectory(
        name="高圆-金黄",
        radius=25,
        z_height=40,
        num_points=40,
        color=ColorPalette.get_color(3)  # 金黄
    )
    trajectories.append(traj5)

    # 渲染所有轨迹
    print("\n渲染轨迹到场景...")
    for i, traj in enumerate(trajectories):
        print(f"  [{i+1}] {traj.name}: {traj.get_num_points()} 点, "
              f"长度 {traj.get_length():.1f}, "
              f"颜色 RGB{tuple(int(c*255) for c in traj.color)}")

        renderer = TrajectoryRenderer(traj)
        actor = renderer.create_actor()

        if actor:
            scene.add_actor(actor, f"trajectory_{i+1}")

    print(f"\n✓ 已渲染 {len(trajectories)} 条轨迹")

    # 显示材质属性信息
    print("\n材质属性设置:")
    print("  - 表面模式: Surface (填充)")
    print("  - 镜面反射: 0.4")
    print("  - 镜面光泽度: 30")
    print("  - 环境光: 0.3")
    print("  - 漫反射: 0.9")
    print("  - 不透明度: 1.0 (完全不透明)")
    print("  - 背面剔除: 关闭 (双面可见)")

    # 显示操作说明
    print("\n" + "="*60)
    print("  交互操作:")
    print("="*60)
    print("  - 鼠标左键拖拽: 旋转视图")
    print("  - 鼠标滚轮:     缩放")
    print("  - 鼠标右键拖拽: 平移")
    print("  - Q键:         退出")
    print("="*60)

    # 启用坐标轴
    scene.enable_axis()

    # 重置相机
    scene.reset_camera()

    # 启动交互
    print("\n启动3D查看器...")
    print("观察轨迹的饱满填充效果和不同颜色！\n")
    scene.start()


def test_color_interpolation():
    """测试颜色渐变效果"""

    print("\n" + "="*60)
    print("  测试颜色渐变")
    print("="*60)

    # 创建场景
    scene = Scene(background_color=(0.1, 0.1, 0.15))

    # 创建渐变色轨迹（红→蓝）
    red = ColorPalette.get_color(1)
    blue = ColorPalette.get_color(6)
    gradient_colors = ColorPalette.interpolate_colors(red, blue, 10)

    print(f"\n生成渐变色轨迹 (红色 → 蓝色, 10条)")

    for i, color in enumerate(gradient_colors):
        # 创建并排的圆形轨迹
        traj = create_circular_trajectory(
            name=f"渐变_{i+1}",
            radius=8,
            z_height=i * 5,
            num_points=30,
            color=color
        )

        print(f"  轨迹 {i+1}: RGB{tuple(int(c*255) for c in color)}")

        renderer = TrajectoryRenderer(traj)
        actor = renderer.create_actor()

        if actor:
            scene.add_actor(actor, f"gradient_{i+1}")

    print(f"\n✓ 已渲染 {len(gradient_colors)} 条渐变轨迹")
    print("\n观察从红色到蓝色的平滑渐变！")

    scene.enable_axis()
    scene.reset_camera()
    scene.start()


def main():
    """主函数"""

    if len(sys.argv) > 1 and sys.argv[1] == "gradient":
        # 测试渐变效果
        test_color_interpolation()
    else:
        # 测试饱满填充效果
        test_filled_trajectory_rendering()

    return 0


if __name__ == "__main__":
    sys.exit(main())
