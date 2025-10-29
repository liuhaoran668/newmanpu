"""
轨迹颜色管理器

提供预设颜色调色板和颜色操作工具
"""

from typing import Tuple, List
import colorsys


class ColorPalette:
    """颜色调色板"""

    # 预设颜色（RGB值，范围0-1）
    PRESETS = {
        1: (1.0, 0.2, 0.2),    # 鲜红
        2: (1.0, 0.6, 0.0),    # 橙色
        3: (1.0, 0.9, 0.1),    # 金黄
        4: (0.2, 0.9, 0.2),    # 鲜绿
        5: (0.0, 0.7, 1.0),    # 天蓝
        6: (0.3, 0.3, 1.0),    # 蓝色
        7: (0.7, 0.2, 1.0),    # 紫色
        8: (1.0, 0.3, 0.7),    # 粉红
        9: (0.9, 0.9, 0.9),    # 白色
        0: (0.5, 0.5, 0.5),    # 灰色
    }

    # 颜色名称（用于显示）
    COLOR_NAMES = {
        1: "鲜红",
        2: "橙色",
        3: "金黄",
        4: "鲜绿",
        5: "天蓝",
        6: "蓝色",
        7: "紫色",
        8: "粉红",
        9: "白色",
        0: "灰色",
    }

    # 专业配色方案
    PROFESSIONAL_SCHEMES = {
        "warm": [(1.0, 0.2, 0.2), (1.0, 0.6, 0.0), (1.0, 0.9, 0.1)],  # 暖色调
        "cool": [(0.2, 0.9, 0.9), (0.3, 0.3, 1.0), (0.7, 0.2, 1.0)],  # 冷色调
        "earth": [(0.6, 0.4, 0.2), (0.8, 0.6, 0.3), (0.5, 0.7, 0.3)], # 大地色
        "neon": [(1.0, 0.1, 0.5), (0.0, 1.0, 0.5), (0.0, 0.5, 1.0)],  # 霓虹色
    }

    @classmethod
    def get_color(cls, index: int) -> Tuple[float, float, float]:
        """
        获取预设颜色

        Args:
            index: 颜色索引 (0-9)

        Returns:
            RGB元组 (r, g, b)，范围0-1
        """
        return cls.PRESETS.get(index, (1.0, 0.6, 0.0))  # 默认橙色

    @classmethod
    def get_color_name(cls, index: int) -> str:
        """获取颜色名称"""
        return cls.COLOR_NAMES.get(index, "未知")

    @classmethod
    def get_all_colors(cls) -> List[Tuple[int, str, Tuple[float, float, float]]]:
        """
        获取所有预设颜色

        Returns:
            [(索引, 名称, RGB)]列表
        """
        return [
            (i, cls.COLOR_NAMES[i], cls.PRESETS[i])
            for i in sorted(cls.PRESETS.keys())
        ]

    @classmethod
    def rgb_to_hex(cls, r: float, g: float, b: float) -> str:
        """
        RGB转十六进制颜色代码

        Args:
            r, g, b: RGB值 (0-1范围)

        Returns:
            十六进制颜色代码，如 "#FF9900"
        """
        return "#{:02X}{:02X}{:02X}".format(
            int(r * 255), int(g * 255), int(b * 255)
        )

    @classmethod
    def hex_to_rgb(cls, hex_color: str) -> Tuple[float, float, float]:
        """
        十六进制颜色代码转RGB

        Args:
            hex_color: 十六进制颜色代码，如 "#FF9900"

        Returns:
            RGB元组 (r, g, b)，范围0-1
        """
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) / 255.0 for i in (0, 2, 4))

    @classmethod
    def adjust_brightness(cls, r: float, g: float, b: float,
                         factor: float) -> Tuple[float, float, float]:
        """
        调整颜色亮度

        Args:
            r, g, b: RGB值 (0-1范围)
            factor: 亮度系数 (>1变亮, <1变暗)

        Returns:
            调整后的RGB元组
        """
        # 转换为HSV，调整V（明度）
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        v = min(1.0, v * factor)
        return colorsys.hsv_to_rgb(h, s, v)

    @classmethod
    def adjust_saturation(cls, r: float, g: float, b: float,
                          factor: float) -> Tuple[float, float, float]:
        """
        调整颜色饱和度

        Args:
            r, g, b: RGB值 (0-1范围)
            factor: 饱和度系数 (>1增强, <1减弱)

        Returns:
            调整后的RGB元组
        """
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        s = min(1.0, s * factor)
        return colorsys.hsv_to_rgb(h, s, v)

    @classmethod
    def interpolate_colors(cls, color1: Tuple[float, float, float],
                          color2: Tuple[float, float, float],
                          steps: int) -> List[Tuple[float, float, float]]:
        """
        在两个颜色之间插值生成渐变色

        Args:
            color1: 起始颜色 RGB
            color2: 结束颜色 RGB
            steps: 插值步数

        Returns:
            渐变色列表
        """
        r1, g1, b1 = color1
        r2, g2, b2 = color2

        colors = []
        for i in range(steps):
            t = i / (steps - 1) if steps > 1 else 0
            r = r1 + (r2 - r1) * t
            g = g1 + (g2 - g1) * t
            b = b1 + (b2 - b1) * t
            colors.append((r, g, b))

        return colors


class TrajectoryColorManager:
    """轨迹颜色管理器"""

    def __init__(self):
        """初始化颜色管理器"""
        self.current_color_index = 2  # 默认橙色
        self.color_history = []  # 颜色历史记录

    def get_current_color(self) -> Tuple[float, float, float]:
        """获取当前选中的颜色"""
        return ColorPalette.get_color(self.current_color_index)

    def get_current_color_name(self) -> str:
        """获取当前颜色名称"""
        return ColorPalette.get_color_name(self.current_color_index)

    def set_color_by_index(self, index: int):
        """
        通过索引设置当前颜色

        Args:
            index: 颜色索引 (0-9)
        """
        if index in ColorPalette.PRESETS:
            self.current_color_index = index
            self.color_history.append(ColorPalette.get_color(index))

    def cycle_color(self, forward: bool = True):
        """
        循环切换颜色

        Args:
            forward: True为向前切换，False为向后切换
        """
        indices = sorted(ColorPalette.PRESETS.keys())
        current_pos = indices.index(self.current_color_index)

        if forward:
            next_pos = (current_pos + 1) % len(indices)
        else:
            next_pos = (current_pos - 1) % len(indices)

        self.set_color_by_index(indices[next_pos])

    def get_complementary_color(self, r: float, g: float, b: float) -> Tuple[float, float, float]:
        """
        获取互补色

        Args:
            r, g, b: RGB值 (0-1范围)

        Returns:
            互补色RGB元组
        """
        h, s, v = colorsys.rgb_to_hsv(r, g, b)
        h = (h + 0.5) % 1.0  # 色相偏移180度
        return colorsys.hsv_to_rgb(h, s, v)

    def print_palette(self):
        """打印颜色调色板"""
        print("\n" + "="*50)
        print("  轨迹颜色调色板")
        print("="*50)
        for index, name, rgb in ColorPalette.get_all_colors():
            hex_code = ColorPalette.rgb_to_hex(*rgb)
            current_mark = " ← 当前" if index == self.current_color_index else ""
            print(f"  [{index}] {name:6s}  {hex_code}  RGB{tuple(int(x*255) for x in rgb)}{current_mark}")
        print("="*50 + "\n")


if __name__ == "__main__":
    """测试颜色管理器"""

    # 创建颜色管理器
    color_mgr = TrajectoryColorManager()

    # 显示调色板
    color_mgr.print_palette()

    # 测试颜色切换
    print("测试颜色切换:")
    for i in range(3):
        color_mgr.cycle_color()
        color = color_mgr.get_current_color()
        name = color_mgr.get_current_color_name()
        print(f"  切换到: {name} - RGB{tuple(int(x*255) for x in color)}")

    # 测试亮度调整
    print("\n测试亮度调整:")
    base_color = ColorPalette.get_color(2)  # 橙色
    print(f"  原始: RGB{tuple(int(x*255) for x in base_color)}")
    brighter = ColorPalette.adjust_brightness(*base_color, 1.5)
    print(f"  变亮: RGB{tuple(int(x*255) for x in brighter)}")
    darker = ColorPalette.adjust_brightness(*base_color, 0.6)
    print(f"  变暗: RGB{tuple(int(x*255) for x in darker)}")

    # 测试互补色
    print("\n测试互补色:")
    comp_color = color_mgr.get_complementary_color(*base_color)
    print(f"  互补色: RGB{tuple(int(x*255) for x in comp_color)}")

    # 测试颜色插值
    print("\n测试颜色渐变 (红→蓝，5步):")
    red = ColorPalette.get_color(1)
    blue = ColorPalette.get_color(6)
    gradient = ColorPalette.interpolate_colors(red, blue, 5)
    for i, color in enumerate(gradient):
        print(f"  步骤{i+1}: RGB{tuple(int(x*255) for x in color)}")
