# Project Structure

## Directory Organization

```
manpu/                          # STL 轨迹编辑器项目根目录
├── src/                        # 源代码包（主应用）
│   ├── __init__.py            # 标识为 Python 包
│   ├── main.py                # 应用入口（TrajectoryEditor 主类）
│   │
│   ├── core/                  # 核心渲染引擎
│   │   ├── __init__.py
│   │   └── scene.py           # Scene 场景管理、MeshActor 网格演员
│   │
│   ├── loaders/               # 文件加载器
│   │   ├── __init__.py
│   │   └── stl_loader.py      # STL 文件加载（Binary/ASCII）
│   │
│   ├── models/                # 数据模型
│   │   ├── __init__.py
│   │   └── trajectory.py      # Trajectory、TrajectoryPoint 类
│   │
│   ├── rendering/             # 渲染器
│   │   ├── __init__.py
│   │   └── trajectory_renderer.py  # RibbonGeometry、TrajectoryRenderer
│   │
│   ├── interactions/          # 用户交互
│   │   ├── __init__.py
│   │   └── surface_picker.py  # SurfacePicker 表面拾取器
│   │
│   ├── algorithms/            # 几何算法（计划中）
│   │   └── __init__.py
│   │
│   ├── data_io/               # 数据导入导出
│   │   ├── __init__.py
│   │   └── trajectory_io.py   # TrajectoryIO JSON 序列化
│   │
│   ├── ui/                    # 用户界面（计划中）
│   │   └── __init__.py        # PyQt5 GUI 组件
│   │
│   └── utils/                 # 工具函数（计划中）
│       └── __init__.py
│
├── examples/                   # 示例 STL 文件
│   ├── sphere.stl             # 球体示例（默认）
│   ├── cylinder.stl           # 圆柱体示例
│   ├── torus.stl              # 圆环示例
│   └── plane.stl              # 平面示例
│
├── data/                       # 运行时数据目录
│   └── trajectories.json      # 保存的轨迹数据
│
├── tests/                      # 单元测试（待完善）
│   └── __init__.py
│
├── .spec-workflow/             # Spec 工作流配置
│   ├── specs/                 # 功能规格文档
│   ├── steering/              # 项目指导文档
│   │   ├── product.md         # 产品愿景
│   │   ├── tech.md            # 技术架构
│   │   └── structure.md       # 项目结构（本文档）
│   └── templates/             # 文档模板
│
├── venv/                       # Python 虚拟环境（不提交）
│
├── run.sh                      # 项目启动脚本
├── requirements.txt            # Python 依赖列表
├── README.md                   # 项目说明
├── USAGE.md                    # 使用指南
├── PROJECT_SUMMARY.md          # 项目摘要
├── BUGFIX-2025-10-28-module-import.md  # 技术文档
└── .gitignore                  # Git 忽略规则
```

### 目录职责说明

| 目录 | 职责 | 依赖关系 |
|------|------|---------|
| `core/` | 场景、相机、渲染器管理 | → VTK |
| `loaders/` | 文件格式解析 | → VTK, NumPy |
| `models/` | 数据结构定义 | → NumPy |
| `rendering/` | 可视化渲染 | → VTK, models/ |
| `interactions/` | 用户输入处理 | → VTK, core/ |
| `algorithms/` | 几何计算算法 | → NumPy, SciPy |
| `data_io/` | 序列化/反序列化 | → models/ |
| `ui/` | 图形用户界面 | → PyQt5, core/ |
| `utils/` | 通用工具函数 | 无依赖 |

## Naming Conventions

### Files

- **模块文件**: `snake_case.py`
  - 示例：`stl_loader.py`, `trajectory_renderer.py`, `surface_picker.py`

- **包标识**: `__init__.py`
  - 作用：标识目录为 Python 包，导出公共 API

- **主程序**: `main.py`
  - 作用：应用入口，包含 `TrajectoryEditor` 主类和 `if __name__ == "__main__"` 逻辑

- **测试文件**: `test_*.py` 或 `*_test.py`（未来）
  - 示例：`test_trajectory.py`, `stl_loader_test.py`

### Code

- **类名**: `PascalCase`
  ```python
  class TrajectoryEditor
  class Scene
  class MeshActor
  class TrajectoryPoint
  ```

- **函数/方法**: `snake_case`
  ```python
  def load_stl_file(path)
  def add_trajectory_point(position, normal)
  def render_ribbon(trajectory)
  ```

- **常量**: `UPPER_SNAKE_CASE`
  ```python
  DEFAULT_WIDTH = 5.0
  MIN_DISTANCE = 2.0
  DEFAULT_COLOR = (1.0, 0.6, 0.0)
  ```

- **私有成员**: `_leading_underscore`
  ```python
  def _compute_tangent(point)  # 内部方法
  self._trajectory_cache = {}   # 内部属性
  ```

- **变量**: `snake_case`
  ```python
  stl_poly_data = loader.load("model.stl")
  trajectory_count = len(self.trajectories)
  ```

### 特殊命名

- **VTK 对象**: 保留 VTK 原有命名（camelCase）
  ```python
  renderer = vtk.vtkRenderer()
  render_window = vtk.vtkRenderWindow()
  ```

- **配置参数**: `snake_case`
  ```python
  default_width = 5.0
  background_color = (0.2, 0.25, 0.3)
  ```

## Import Patterns

### Import Order（PEP 8 标准）

```python
# 1. 标准库导入
import sys
import json
from pathlib import Path

# 2. 第三方库导入
import vtk
import numpy as np
from scipy import interpolate

# 3. 包内相对导入
from .core.scene import Scene, MeshActor
from .models.trajectory import Trajectory, TrajectoryPoint
from ..rendering.trajectory_renderer import TrajectoryRenderer
```

### Module/Package Organization

#### 包内相对导入（推荐）

```python
# 在 src/main.py 中
from .loaders.stl_loader import STLLoader
from .core.scene import Scene
from .models.trajectory import Trajectory

# 在 src/rendering/trajectory_renderer.py 中
from ..models.trajectory import Trajectory  # 上一级
from ..core.scene import Scene
```

**原因**:
- ✅ 包可移植性：重命名 `src/` 无需修改内部导入
- ✅ 明确层级关系
- ✅ 避免命名空间污染

#### 绝对导入（外部使用）

```python
# 在 tests/ 或外部脚本中
from src.loaders.stl_loader import STLLoader
from src.models.trajectory import Trajectory
```

### 启动方式

**必须使用模块方式启动**（支持相对导入）：
```bash
python -m src.main examples/sphere.stl
```

**不要使用**（会导致相对导入失败）：
```bash
python src/main.py  # ❌ 错误
```

### 导入陷阱和解决方案

#### 陷阱 1: 循环导入

**问题**:
```python
# models/trajectory.py
from rendering.trajectory_renderer import TrajectoryRenderer

# rendering/trajectory_renderer.py
from models.trajectory import Trajectory  # 循环！
```

**解决方案**:
```python
# 使用类型提示 + TYPE_CHECKING
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from rendering.trajectory_renderer import TrajectoryRenderer
```

#### 陷阱 2: 命名冲突

**问题**: `src/io/` 与 Python 标准库 `io` 冲突

**解决方案**: 重命名为 `src/data_io/`

## Code Structure Patterns

### Module/Class Organization

标准模块结构（`src/models/trajectory.py` 示例）：

```python
"""
轨迹数据模型

定义 Trajectory 和 TrajectoryPoint 类
"""

# 1. 导入
import uuid
from dataclasses import dataclass
from typing import List, Tuple
import numpy as np

# 2. 常量
DEFAULT_WIDTH = 5.0
DEFAULT_COLOR = (1.0, 0.6, 0.0)

# 3. 数据类/类型定义
@dataclass
class TrajectoryPoint:
    """轨迹点数据"""
    position: Tuple[float, float, float]
    normal: Tuple[float, float, float]
    tangent: Tuple[float, float, float] = None
    cell_id: int = -1

# 4. 主实现
class Trajectory:
    """轨迹数据容器"""

    def __init__(self, width=DEFAULT_WIDTH):
        self.id = str(uuid.uuid4())
        self.width = width
        self.points: List[TrajectoryPoint] = []

    def add_point(self, point: TrajectoryPoint) -> None:
        """添加轨迹点"""
        self.points.append(point)

    def _compute_tangent(self, index: int) -> np.ndarray:
        """内部方法：计算切向量"""
        # 实现细节...
        pass

# 5. 辅助函数
def compute_trajectory_length(trajectory: Trajectory) -> float:
    """计算轨迹总长度"""
    # 实现...
    pass
```

### Function/Method Organization

**标准函数结构**：

```python
def add_trajectory_point(
    self,
    position: Tuple[float, float, float],
    normal: Tuple[float, float, float]
) -> bool:
    """
    添加轨迹点到当前轨迹

    Args:
        position: 3D 坐标 (x, y, z)
        normal: 表面法向量 (nx, ny, nz)

    Returns:
        bool: 是否成功添加
    """
    # 1. 参数验证
    if not self.is_drawing:
        print("⚠ 未处于绘制模式")
        return False

    if self.current_trajectory is None:
        print("⚠ 没有活动轨迹")
        return False

    # 2. 核心逻辑
    point = TrajectoryPoint(
        position=position,
        normal=normal
    )
    self.current_trajectory.add_point(point)

    # 3. 副作用处理
    self._update_renderer()

    # 4. 返回结果
    return True
```

### File Organization Principles

#### 单一职责

**一个文件 = 一个主要功能**：

✅ **Good**:
```
src/loaders/stl_loader.py       # 只负责 STL 加载
src/rendering/trajectory_renderer.py  # 只负责轨迹渲染
```

❌ **Bad**:
```
src/utils.py  # 包含加载、渲染、交互各种功能
```

#### 相关性分组

**相关的类可以放在同一文件**：

```python
# src/models/trajectory.py
class TrajectoryPoint:  # 数据类
    pass

class Trajectory:  # 容器类
    pass
```

#### 公共 API 优先

```python
# src/models/__init__.py
"""
数据模型模块

公共 API:
- Trajectory: 轨迹数据容器
- TrajectoryPoint: 轨迹点数据
"""

from .trajectory import Trajectory, TrajectoryPoint

__all__ = ["Trajectory", "TrajectoryPoint"]
```

## Code Organization Principles

### 1. **Single Responsibility（单一职责）**

每个模块/类只做一件事：

```python
# ✅ Good: 职责清晰
class STLLoader:
    """只负责加载 STL 文件"""
    def load(self, path): ...

class TrajectoryRenderer:
    """只负责渲染轨迹"""
    def render(self, trajectory): ...

# ❌ Bad: 职责混乱
class TrajectoryManager:
    """又加载又渲染又保存"""
    def load_stl(self, path): ...
    def render_trajectory(self, trajectory): ...
    def save_to_json(self, data): ...
```

### 2. **Modularity（模块化）**

清晰的模块边界，低耦合高内聚：

```python
# loaders/ 不依赖 rendering/
# rendering/ 不依赖 data_io/
# models/ 不依赖任何业务模块
```

### 3. **Testability（可测试性）**

代码结构便于测试：

```python
# ✅ Good: 纯函数，易测试
def compute_distance(p1, p2):
    return np.linalg.norm(p1 - p2)

# ❌ Bad: 依赖全局状态，难测试
def compute_distance(self):
    return np.linalg.norm(self.last_point - self.current_point)
```

### 4. **Consistency（一致性）**

遵循项目已有模式：

- 所有 Loader 都继承 `BaseLoader`（未来）
- 所有 Renderer 都实现 `render()` 方法
- 所有 IO 类都有 `save()` 和 `load()` 方法

## Module Boundaries

### 依赖方向规则

```
main.py
  ↓
interactions/  ←→  rendering/
  ↓                  ↓
algorithms/    core/
  ↓           ↓
models/  ←  loaders/
  ↓
data_io/
```

**规则**:
1. **向下依赖**：高层依赖低层，不能反向
2. **同层隔离**：`loaders/` 和 `rendering/` 不互相依赖
3. **核心独立**：`models/` 不依赖任何业务模块

### Core vs Application

- **Core** (`core/`, `models/`):
  - 纯数据和基础功能
  - 无业务逻辑
  - 可独立测试

- **Application** (`interactions/`, `rendering/`, `main.py`):
  - 业务逻辑
  - 用户交互
  - 依赖 Core

### Public API vs Internal

#### Public API（通过 `__init__.py` 导出）

```python
# src/models/__init__.py
from .trajectory import Trajectory, TrajectoryPoint
__all__ = ["Trajectory", "TrajectoryPoint"]
```

#### Internal（不导出）

```python
# src/rendering/trajectory_renderer.py
class RibbonGeometry:  # 内部实现，不导出
    pass
```

### Stable vs Experimental

- **Stable**: `models/`, `loaders/`, `data_io/`
  - API 稳定，向后兼容

- **Experimental**: `algorithms/`, `ui/`
  - 可能变动，标记为 Beta

## Code Size Guidelines

### File Size

- **理想**: < 300 行/文件
- **最大**: < 500 行/文件
- **超过**: 考虑拆分

**例外**: 数据模型文件可以稍大（< 800 行）

### Function/Method Size

- **理想**: < 50 行/函数
- **最大**: < 100 行/函数
- **超过**: 提取子函数

```python
# ✅ Good: 小函数
def load_stl(self, path):
    data = self._read_file(path)
    poly_data = self._parse_stl(data)
    return self._optimize_mesh(poly_data)

# ❌ Bad: 巨型函数
def load_stl(self, path):
    # 200 行代码...
```

### Class Complexity

- **方法数**: < 20 个公共方法
- **嵌套深度**: ≤ 3 层
- **圈复杂度**: < 10

### Nesting Depth

**最大嵌套**: 3 层

```python
# ❌ Bad: 4 层嵌套
def process(self):
    if condition1:
        for item in items:
            if condition2:
                for sub in subitems:
                    # 太深了！
                    pass

# ✅ Good: 早返回 + 提取函数
def process(self):
    if not condition1:
        return

    for item in items:
        self._process_item(item)

def _process_item(self, item):
    if not condition2:
        return

    for sub in item.subitems:
        self._process_sub(sub)
```

## Dashboard/Monitoring Structure（计划中）

### 未来结构

```
src/
└── dashboard/              # 独立的 Dashboard 子系统
    ├── __init__.py
    ├── server.py          # Flask/FastAPI 服务器
    ├── routes/            # API 路由
    │   ├── api.py        # REST API
    │   └── websocket.py  # WebSocket 实时推送
    ├── static/            # 前端资源
    │   ├── js/           # JavaScript
    │   ├── css/          # 样式
    │   └── assets/       # 图片等
    └── templates/         # HTML 模板
        └── index.html    # 主页面
```

### Separation of Concerns

- **Dashboard 独立运行**:
  ```bash
  python -m src.dashboard.server --port 3000
  ```

- **最小依赖**:
  - 只依赖 `models/` 和 `data_io/`
  - 不依赖 VTK 或渲染模块

- **可选启用**:
  - 主程序可以不启动 Dashboard
  - Dashboard 可以独立查看已保存的数据

## Documentation Standards

### Docstring 风格（Google Style）

```python
def add_point(self, position: Tuple[float, float, float],
              normal: Tuple[float, float, float]) -> None:
    """
    添加轨迹点到当前轨迹

    该方法会自动计算切向量并更新渲染器。如果距离上一点太近
    （< min_distance），则会被忽略。

    Args:
        position: 3D 坐标 (x, y, z)，单位：毫米
        normal: 表面法向量 (nx, ny, nz)，需要是单位向量

    Raises:
        ValueError: 如果 normal 不是单位向量
        RuntimeError: 如果未处于绘制模式

    Example:
        >>> editor.start_drawing()
        >>> editor.add_point((0, 0, 0), (0, 0, 1))
        >>> editor.add_point((10, 0, 0), (0, 0, 1))

    Note:
        该方法会触发渲染器更新，可能有性能开销。
    """
    pass
```

### Module Documentation

```python
"""
轨迹渲染器模块

提供基于 VTK 的轨迹可视化功能，支持多种渲染模式：
- Ribbon: 带状轨迹（默认）
- Tube: 管状轨迹
- Line: 简单线条

Classes:
    RibbonGeometry: Ribbon 几何体生成器
    TrajectoryRenderer: 轨迹渲染器主类

Example:
    >>> renderer = TrajectoryRenderer(scene, trajectory)
    >>> renderer.render()
    >>> renderer.update_width(10.0)
"""
```

### README for Modules

每个主要模块应有 README：

```
src/algorithms/README.md
src/rendering/README.md
src/ui/README.md
```

### Inline Comments

**只在必要时使用**：

```python
# ✅ Good: 解释为什么
# VTK 使用右手坐标系，需要翻转 Y 轴
normal = (normal[0], -normal[1], normal[2])

# ❌ Bad: 重复代码含义
# 设置宽度为 5.0
self.width = 5.0
```

---

**Document Version**: 1.0
**Last Updated**: 2025-10-28
**Status**: Draft
