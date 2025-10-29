# 轨迹显示与颜色管理功能说明

## 功能概述

本项目实现了**饱满的轨迹显示**和**动态颜色管理**功能，用于在STL三角网格表面绘制和编辑具有填充效果的彩色轨迹。

---

## 一、饱满轨迹显示

### 1.1 视觉效果特点

轨迹渲染采用**完全填充**的Ribbon（带状）几何体，具有以下特点：

- ✅ **完全不透明** (Opacity = 1.0)
- ✅ **Surface填充模式** (实心而非线框)
- ✅ **优化的光照参数**：
  - 镜面反射强度: 0.4
  - 镜面光泽度: 30 (锐利高光)
  - 环境光: 0.3 (增强暗部细节)
  - 漫反射: 0.9 (主要光照)
- ✅ **双面可见** (关闭背面剔除)
- ✅ **平滑法线** (自动计算顶点和面法线)

### 1.2 实现原理

轨迹渲染流程：

```
轨迹点 → 切向量计算 → 副法向量生成 → 左右边缘点 → 三角形条带 → 法线计算 → VTK渲染
```

**关键代码位置：**
- `src/rendering/trajectory_renderer.py:151-167` - 材质属性设置
- `src/rendering/trajectory_renderer.py:46-92` - Ribbon几何体生成
- `src/rendering/trajectory_renderer.py:99-107` - 法线计算

### 1.3 技术细节

**Ribbon几何体生成算法：**

1. 对于轨迹上的每个点 `P[i]`：
   - 计算切向量 `T` (轨迹方向)
   - 计算副法向量 `B = T × N` (N为表面法向量)
   - 生成左右边缘点：
     - `Left[i] = P[i] - (width/2) × B`
     - `Right[i] = P[i] + (width/2) × B`

2. 连接相邻边缘点生成三角形条带：
   ```
   Left[i] ——— Left[i+1]
      |\          |
      | \         |
      |  \        |
      |   \       |
      |    \      |
   Right[i] ——— Right[i+1]
   ```

3. 使用 `vtkPolyDataNormals` 自动计算平滑法线

---

## 二、颜色管理系统

### 2.1 预设颜色调色板

提供 **10种** 精心设计的预设颜色：

| 键位 | 颜色名称 | RGB (0-255) | 十六进制 | 应用场景 |
|------|----------|-------------|----------|----------|
| 1    | 鲜红     | (255, 51, 51) | #FF3333 | 警告、高优先级 |
| 2    | 橙色     | (255, 153, 0) | #FF9900 | 默认、常规操作 |
| 3    | 金黄     | (255, 230, 26) | #FFE61A | 重点标记 |
| 4    | 鲜绿     | (51, 230, 51) | #33E633 | 成功、确认 |
| 5    | 天蓝     | (0, 179, 255) | #00B3FF | 信息、中性 |
| 6    | 蓝色     | (77, 77, 255) | #4D4DFF | 冷色调主体 |
| 7    | 紫色     | (179, 51, 255) | #B333FF | 特殊标记 |
| 8    | 粉红     | (255, 77, 179) | #FF4DB3 | 装饰、辅助 |
| 9    | 白色     | (230, 230, 230) | #E6E6E6 | 高对比度 |
| 0    | 灰色     | (128, 128, 128) | #808080 | 低优先级 |

### 2.2 快捷键操作

#### 颜色切换 (绘制时)
- **数字键 0-9**: 直接切换到对应颜色
- **N键**: 循环切换到下一个颜色
- **P键**: 显示完整调色板

#### 轨迹颜色修改 (已有轨迹)
1. **[键**: 选择上一条轨迹
2. **]键**: 选择下一条轨迹
3. **数字键**: 切换当前颜色
4. **R键**: 将选中轨迹改为当前颜色

### 2.3 颜色管理类

**关键类：**

#### `ColorPalette` (调色板工具类)
```python
# 获取预设颜色
color = ColorPalette.get_color(2)  # 橙色

# RGB ↔ 十六进制转换
hex_code = ColorPalette.rgb_to_hex(1.0, 0.6, 0.0)  # "#FF9900"
rgb = ColorPalette.hex_to_rgb("#FF9900")  # (1.0, 0.6, 0.0)

# 亮度调整
brighter = ColorPalette.adjust_brightness(r, g, b, 1.5)  # 变亮50%
darker = ColorPalette.adjust_brightness(r, g, b, 0.6)   # 变暗40%

# 颜色渐变
gradient = ColorPalette.interpolate_colors(red, blue, 10)  # 10步渐变
```

#### `TrajectoryColorManager` (轨迹颜色管理器)
```python
# 创建管理器
color_mgr = TrajectoryColorManager()

# 获取当前颜色
current_color = color_mgr.get_current_color()  # (r, g, b)
color_name = color_mgr.get_current_color_name()  # "橙色"

# 切换颜色
color_mgr.set_color_by_index(5)  # 设置为天蓝色
color_mgr.cycle_color()  # 循环切换

# 显示调色板
color_mgr.print_palette()
```

**代码位置：**
- `src/rendering/color_palette.py` - 颜色管理类实现
- `src/main.py:391-484` - 主程序中的颜色操作方法

---

## 三、使用示例

### 3.1 绘制多色轨迹

```bash
# 启动编辑器
python -m src.main examples/sphere.stl

# 操作流程：
# 1. 按 P 键查看调色板
# 2. 按 1 键选择鲜红色
# 3. 按 D 键开始绘制
# 4. 在模型表面点击绘制红色轨迹
# 5. 按 D 键结束绘制
# 6. 按 4 键切换到鲜绿色
# 7. 重复步骤3-5绘制绿色轨迹
```

### 3.2 修改已有轨迹颜色

```bash
# 假设已绘制3条轨迹
# 1. 按 [ 或 ] 键选择要修改的轨迹
#    (终端会显示: "✓ 已选择轨迹 2/3: Trajectory_2, 颜色: RGB(255, 153, 0)")
# 2. 按 7 键选择紫色
# 3. 按 R 键应用颜色
#    (终端显示: "✓ 轨迹 2 颜色已更改: 从 RGB(255, 153, 0) → 紫色 RGB(179, 51, 255)")
```

### 3.3 运行测试程序

```bash
# 测试饱满填充效果和多色轨迹
python test_trajectory_rendering.py

# 测试颜色渐变效果
python test_trajectory_rendering.py gradient
```

测试程序会创建5条不同颜色的示例轨迹：
- 螺旋线 (鲜红色)
- 圆形 (鲜绿色)
- 波浪线 (蓝色)
- 小螺旋 (紫色)
- 高圆 (金黄色)

---

## 四、技术架构

### 4.1 模块关系图

```
TrajectoryEditor (主程序)
    ├── TrajectoryColorManager (颜色管理器)
    │   └── ColorPalette (调色板)
    ├── Trajectory (轨迹数据模型)
    └── TrajectoryRenderer (轨迹渲染器)
        └── RibbonGeometry (Ribbon几何生成)
            └── vtkPolyData (VTK几何体)
```

### 4.2 数据流

```
用户按键 → TrajectoryEditor._on_key_press()
         → TrajectoryColorManager.set_color_by_index()
         → Trajectory.color 更新
         → TrajectoryRenderer.set_color()
         → vtkActor.GetProperty().SetColor()
         → Scene.render()
         → 屏幕显示更新
```

### 4.3 关键文件清单

| 文件路径 | 功能 | 代码行数 |
|---------|------|---------|
| `src/rendering/trajectory_renderer.py` | 轨迹渲染器 | 253行 |
| `src/rendering/color_palette.py` | 颜色管理系统 | 268行 |
| `src/models/trajectory.py` | 轨迹数据模型 | 275行 |
| `src/main.py` | 主程序集成 | 585行 |
| `test_trajectory_rendering.py` | 测试脚本 | 382行 |

---

## 五、设计原则体现

### 5.1 SOLID原则

- **单一职责 (S)**:
  - `ColorPalette` 仅负责颜色数据和转换
  - `TrajectoryColorManager` 负责状态管理
  - `TrajectoryRenderer` 负责渲染逻辑

- **开闭原则 (O)**:
  - 颜色系统通过扩展 `PRESETS` 字典即可添加新颜色
  - 无需修改现有渲染代码

- **里氏替换 (L)**:
  - 所有轨迹对象均可互换使用

- **接口隔离 (I)**:
  - `ColorPalette` 提供静态方法，无需实例化
  - `TrajectoryColorManager` 提供状态管理接口

- **依赖倒置 (D)**:
  - 依赖抽象的 `Trajectory` 和颜色元组，而非具体实现

### 5.2 其他原则

- **KISS (简单至上)**:
  - 颜色用RGB三元组表示，简单直接
  - 快捷键设计直观 (数字键对应颜色)

- **DRY (不重复)**:
  - 颜色转换逻辑统一在 `ColorPalette` 中
  - 渲染参数统一配置

- **YAGNI (精益求精)**:
  - 仅实现必要的10种预设颜色
  - 保留扩展接口但不过度设计

---

## 六、性能优化

### 6.1 渲染性能

- 使用 `vtkPolyDataNormals` 一次性计算所有法线
- 关闭不必要的背面剔除
- 合理的三角形条带拓扑结构

### 6.2 内存优化

- 颜色数据为不可变元组
- 复用 `TrajectoryRenderer` 实例
- 按需更新渲染 (`update()` 方法)

### 6.3 响应速度

- 颜色切换即时生效
- 使用 `scene.render()` 立即刷新显示

---

## 七、扩展建议

### 7.1 可能的功能扩展

1. **颜色选择器UI**: 添加可视化颜色选择对话框
2. **自定义颜色**: 支持用户输入RGB值
3. **颜色主题**: 预设多套配色方案（暖色、冷色、大地色等）
4. **轨迹分组**: 按颜色对轨迹分组管理
5. **导出颜色信息**: 在JSON文件中保存颜色数据

### 7.2 代码扩展点

```python
# 添加新颜色到调色板
ColorPalette.PRESETS[11] = (0.8, 0.2, 0.3)  # 深红
ColorPalette.COLOR_NAMES[11] = "深红"

# 自定义配色方案
ColorPalette.PROFESSIONAL_SCHEMES["custom"] = [
    (1.0, 0.0, 0.0),
    (0.0, 1.0, 0.0),
    (0.0, 0.0, 1.0)
]
```

---

## 八、故障排查

### 8.1 常见问题

**Q: 轨迹显示不是填充的，而是线框？**
- 检查 `trajectory_renderer.py:156` 是否调用了 `SetRepresentationToSurface()`

**Q: 轨迹颜色切换后没有变化？**
- 确认是否调用了 `scene.render()` 刷新显示
- 检查颜色索引是否在 0-9 范围内

**Q: 颜色显示偏暗？**
- 调整 `Ambient` 和 `Diffuse` 参数 (trajectory_renderer.py:161-162)
- 检查场景光照设置

### 8.2 调试建议

```python
# 打印当前颜色
print(f"当前颜色: {color_mgr.get_current_color()}")

# 验证材质属性
property = actor.GetProperty()
print(f"不透明度: {property.GetOpacity()}")
print(f"表面模式: {property.GetRepresentation()}")  # 2 = Surface

# 检查轨迹点数
print(f"轨迹点数: {trajectory.get_num_points()}")
```

---

## 九、参考资源

### 9.1 VTK文档
- [vtkProperty](https://vtk.org/doc/nightly/html/classvtkProperty.html) - 材质属性设置
- [vtkPolyDataNormals](https://vtk.org/doc/nightly/html/classvtkPolyDataNormals.html) - 法线计算

### 9.2 项目文件
- `README.md` - 项目总体说明
- `USAGE.md` - 使用指南
- `src/rendering/trajectory_renderer.py` - 渲染器源码

---

## 联系与反馈

如有问题或建议，请查阅项目主文档或提交Issue。

**最后更新**: 2025-10-29
**版本**: 1.0.0
