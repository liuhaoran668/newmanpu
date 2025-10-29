# STL轨迹编辑器 - 使用指南

## 快速开始

### 1. 生成示例STL文件

```bash
# 激活虚拟环境
source venv/bin/activate

# 生成示例文件
python create_examples.py
```

这将在 `examples/` 目录下创建以下示例文件：
- `sphere.stl` - 球体
- `cylinder.stl` - 圆柱体
- `torus.stl` - 圆环
- `plane.stl` - 平面

### 2. 启动编辑器

```bash
# 使用示例球体文件
python src/main.py examples/sphere.stl

# 或使用自己的STL文件
python src/main.py path/to/your/model.stl
```

## 操作指南

### 📐 基本视图操作

- **鼠标左键拖拽**: 旋转视图
- **鼠标滚轮**: 缩放视图
- **鼠标右键拖拽**: 平移视图

### ✏️ 轨迹绘制

#### 方法1: 点击绘制

1. 按 `D` 键开始绘制模式
2. 在STL表面点击鼠标左键，逐点创建轨迹
3. 再次按 `D` 键结束绘制

#### 方法2: 拖拽绘制

1. 按 `D` 键开始绘制模式
2. 按住 `Shift` 键 + 鼠标左键拖拽，连续绘制轨迹
3. 按 `D` 键结束绘制

### 🎨 轨迹编辑

- **`+`**: 增加轨迹宽度（调整最后一条轨迹）
- **`-`**: 减小轨迹宽度
- **`C`**: 删除最后一条轨迹

### 💾 数据管理

- **`S`**: 保存所有轨迹到 `data/trajectories.json`
- **`L`**: 从 `data/trajectories.json` 加载轨迹

### ℹ️ 其他功能

- **`H`**: 显示帮助信息
- **`Q`**: 退出程序

## 轨迹数据格式

轨迹以JSON格式保存，结构如下：

```json
{
  "version": "1.0",
  "trajectories": [
    {
      "id": "uuid",
      "name": "Trajectory_1",
      "width": 5.0,
      "fit_level": 1.0,
      "color": [1.0, 0.6, 0.0],
      "points": [
        {
          "position": [x, y, z],
          "normal": [nx, ny, nz],
          "tangent": [tx, ty, tz],
          "cell_id": 123
        }
      ]
    }
  ]
}
```

## 高级用法

### 编程方式使用

```python
from src.loaders.stl_loader import STLLoader
from src.models.trajectory import Trajectory, TrajectoryPoint
from src.rendering.trajectory_renderer import TrajectoryRenderer
from src.io.trajectory_io import TrajectoryIO

# 加载STL
loader = STLLoader()
poly_data = loader.load("model.stl")

# 创建轨迹
trajectory = Trajectory(width=10.0)
trajectory.add_point(TrajectoryPoint(
    position=[0, 0, 0],
    normal=[0, 0, 1]
))

# 保存轨迹
TrajectoryIO.save_trajectory(trajectory, "my_trajectory.json")
```

### 自定义轨迹参数

可以通过修改 `src/main.py` 中的参数自定义：

```python
self.default_width = 5.0  # 默认轨迹宽度
self.default_color = (1.0, 0.6, 0.0)  # 默认颜色（橙色）
self.min_distance = 2.0  # 采样最小距离
```

## 故障排除

### 问题: 无法加载STL文件

**解决方案**:
- 确保STL文件格式正确（Binary或ASCII）
- 检查文件路径是否正确
- 尝试使用示例文件测试

### 问题: 轨迹绘制不响应

**解决方案**:
- 确保已按 `D` 键进入绘制模式
- 检查是否正确点击在STL表面上
- 尝试调整视角，确保表面可见

### 问题: 轨迹显示异常

**解决方案**:
- 尝试调整轨迹宽度（+/-键）
- 检查STL模型的法线是否正确
- 重新生成轨迹

## 开发路线图

### 已实现功能 ✅

- [x] STL文件加载和渲染
- [x] 鼠标表面投影和拾取
- [x] 轨迹点击和拖拽绘制
- [x] Ribbon带状轨迹渲染
- [x] 轨迹宽度实时调整
- [x] JSON格式导入导出

### 计划中功能 🚧

- [ ] 轨迹贴合度调整（插值平滑）
- [ ] 轨迹偏移功能（平移、法向偏移）
- [ ] 轨迹选择和高亮
- [ ] 多轨迹管理界面
- [ ] Qt图形界面
- [ ] 轨迹点编辑（插入、删除、移动）
- [ ] 导出为G-code格式
- [ ] 轨迹分析工具（曲率、长度等）

## 技术架构

```
src/
├── core/           # 核心渲染引擎
│   └── scene.py    # 场景管理、相机控制
├── loaders/        # 文件加载器
│   └── stl_loader.py
├── models/         # 数据模型
│   └── trajectory.py
├── rendering/      # 渲染器
│   └── trajectory_renderer.py
├── interactions/   # 交互控制
│   └── surface_picker.py
├── io/             # 数据IO
│   └── trajectory_io.py
└── main.py         # 主程序入口
```

## 贡献

欢迎提交问题和改进建议！

## 许可证

MIT License
