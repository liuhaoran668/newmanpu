# Technology Stack

## Project Type

**桌面 3D 可视化应用程序**

STL 轨迹编辑器是一个基于 Python 的桌面应用，使用 VTK（Visualization Toolkit）提供高性能 3D 图形渲染，支持交互式轨迹编辑和可视化。

## Core Technologies

### Primary Language(s)

- **Language**: Python 3.10+
  - 选择理由：丰富的科学计算生态、快速原型开发、VTK 官方支持
  - 类型提示：使用 Python 3.10+ 的类型注解提高代码质量
- **Runtime**: CPython 3.10/3.11
- **Package Manager**: pip + venv（虚拟环境隔离）

### Key Dependencies/Libraries

#### 核心依赖
- **VTK >= 9.3.0**: 3D 可视化引擎
  - 用途：场景渲染、相机控制、交互器、几何体处理
  - 版本要求：9.3+ 提供更好的 Python 绑定和性能优化

- **NumPy >= 1.24.0**: 数值计算库
  - 用途：向量运算、矩阵变换、几何算法
  - 高性能的 C 扩展保证计算效率

- **SciPy >= 1.10.0**: 科学计算库
  - 用途：插值算法、样条曲线、数值优化
  - 用于轨迹平滑和曲线拟合

#### UI 框架
- **PyQt5 >= 5.15.0**: 图形用户界面（计划中）
  - 用途：参数面板、轨迹列表、菜单栏
  - 替代方案：PySide6（Qt 官方绑定）

#### 辅助库
- **Matplotlib >= 3.7.0**: 2D 绘图和数据可视化
  - 用途：轨迹分析、曲率图表、统计可视化

#### 开发工具
- **pytest >= 7.4.0**: 单元测试框架
- **black >= 23.0.0**: 代码格式化工具（PEP 8）
- **flake8 >= 6.0.0**: 代码风格检查

### Application Architecture

**分层模块化架构**

```
应用层（main.py）
    ↓
交互层（interactions/）- 用户输入处理
    ↓
业务逻辑层（models/, algorithms/）- 数据模型和算法
    ↓
渲染层（rendering/, core/）- 3D 可视化
    ↓
数据层（data_io/, loaders/）- 文件 I/O
```

**设计模式**：
- **MVC 变体**: Scene（Model）+ Renderer（View）+ Interactor（Controller）
- **策略模式**: 不同的轨迹渲染策略（Ribbon、Line、Tube）
- **工厂模式**: STL Loader、Trajectory Renderer 创建
- **单例模式**: Scene 场景管理

### Data Storage

- **Primary Storage**: 本地文件系统（JSON）
  - 轨迹数据：`.spec-workflow/specs/*/trajectories.json`
  - 配置文件：INI 或 TOML 格式（未来）

- **Data Formats**:
  - **STL**: Binary/ASCII 格式（输入）
  - **JSON**: 轨迹数据（存储）
  - **G-code**: CNC/3D 打印路径（计划导出）

- **In-Memory**: Python 对象图
  - `Trajectory` 对象列表
  - VTK `vtkPolyData` 网格缓存

### External Integrations

**当前**: 无外部 API 集成（独立应用）

**计划中**:
- **文件格式支持**: OBJ、PLY、STL 扩展格式
- **导出接口**: G-code 生成器、CSV 导出器
- **插件系统**: Python 动态加载自定义算法模块

### Monitoring & Dashboard Technologies

**当前实现**: 控制台输出 + VTK 窗口

**未来计划**:
- **Dashboard Framework**: React + Vite（Web 版）
  - 实时显示轨迹统计、操作历史
  - 参数调整面板

- **Real-time Communication**: WebSocket（未来）
  - Python 后端推送轨迹更新
  - 前端实时渲染预览

- **Visualization**:
  - Three.js（Web 3D 渲染）
  - Chart.js（统计图表）

## Development Environment

### Build & Development Tools

- **Build System**: 无需编译（Python 解释执行）
- **Package Management**:
  ```bash
  pip install -r requirements.txt
  ```
- **Development Workflow**:
  - 虚拟环境隔离（venv）
  - 启动脚本：`./run.sh` 或 `python -m src.main`
  - 热重载：手动重启（未来可集成 watchdog）

### Code Quality Tools

- **Static Analysis**:
  - `flake8`（PEP 8 合规性检查）
  - `mypy`（类型检查，计划中）

- **Formatting**:
  - `black`（自动格式化，line-length=88）
  - 配置：`pyproject.toml`

- **Testing Framework**:
  - `pytest`（单元测试）
  - 目标覆盖率：> 70%
  - 测试目录：`tests/`

- **Documentation**:
  - Docstring 风格：Google Style
  - 生成工具：Sphinx（计划中）

### Version Control & Collaboration

- **VCS**: Git
- **Branching Strategy**:
  - `main` - 稳定版本
  - `develop` - 开发分支
  - `feature/*` - 功能分支
  - `bugfix/*` - 修复分支

- **Code Review**:
  - Pull Request 审查
  - AI 辅助代码审查（Claude Code）

- **Commit Convention**:
  - Conventional Commits（通过自定义 slash command）
  - 格式：`type(scope): description`

### Dashboard Development

**计划中**:
- **Live Reload**: Vite HMR（Web Dashboard）
- **Port Management**: 动态端口分配（避免冲突）
- **Multi-Instance**: 支持多个项目同时运行

## Deployment & Distribution

### Target Platforms

- **Primary**: macOS、Linux、Windows
- **Requirements**:
  - Python 3.10+
  - OpenGL 3.2+（VTK 渲染需求）
  - 2GB+ RAM

### Distribution Method

**当前**:
- Git 仓库克隆
- 手动安装依赖

**未来**:
- **PyPI 包**: `pip install stl-trajectory-editor`
- **独立可执行文件**: PyInstaller 打包（单文件分发）
- **容器化**: Docker 镜像（用于服务器部署）

### Installation

```bash
# 1. 克隆仓库
git clone <repo-url>

# 2. 创建虚拟环境
python3 -m venv venv
source venv/bin/activate

# 3. 安装依赖
pip install -r requirements.txt

# 4. 运行
./run.sh examples/sphere.stl
```

### Update Mechanism

**当前**: `git pull` + `pip install -U -r requirements.txt`

**未来**: 内置更新检查和自动更新

## Technical Requirements & Constraints

### Performance Requirements

- **渲染性能**:
  - 目标帧率：≥ 30 FPS（100 万三角面）
  - 交互延迟：< 50ms（点击到响应）

- **内存占用**:
  - 基础运行：< 200MB
  - 大模型（500 万面）：< 1GB

- **启动时间**: < 3 秒（加载大型 STL）

### Compatibility Requirements

- **Python Versions**: 3.10, 3.11, 3.12
- **Operating Systems**:
  - macOS 11+ (Big Sur)
  - Ubuntu 20.04+
  - Windows 10+

- **Graphics Requirements**:
  - OpenGL 3.2+ 支持
  - 独立显卡推荐（集成显卡可用但性能下降）

### Security & Compliance

- **File Handling**:
  - STL 文件解析：防止恶意构造的 STL 导致崩溃
  - JSON 反序列化：验证数据结构

- **Data Privacy**:
  - 所有数据本地存储
  - 无网络请求（除非启用未来的协作功能）

- **Code Injection**:
  - 避免 `eval()` 和动态代码执行
  - 插件系统需要沙箱隔离（未来）

### Scalability & Reliability

- **Model Size Support**:
  - 小型：< 10 万面（流畅）
  - 中型：10-100 万面（良好）
  - 大型：100-500 万面（可用）
  - 超大：> 500 万面（需要优化）

- **Trajectory Complexity**:
  - 轨迹点数：< 10,000 点/轨迹
  - 轨迹数量：< 100 条/场景

- **Reliability**:
  - 自动保存机制（防止数据丢失）
  - 异常恢复（保存操作历史）

## Technical Decisions & Rationale

### Decision Log

#### 1. **选择 VTK 而非 Three.js/OpenGL**

**决策**: 使用 VTK 作为核心渲染引擎

**原因**:
- ✅ 成熟稳定：20+ 年开发历史，久经考验
- ✅ 科学可视化专长：专为 3D 科学数据设计
- ✅ Python 集成：官方 Python 绑定，生态完善
- ✅ 内置算法：投影、求交、表面贴合等几何算法
- ✅ 高性能：C++ 核心，OpenGL 后端

**替代方案**:
- ❌ Three.js：需要 Web 技术栈，桌面性能不如原生
- ❌ OpenGL 直接编程：开发周期长，重复造轮子
- ❌ Blender Python API：过于重量级，不适合专用工具

#### 2. **使用相对导入而非绝对导入**

**决策**: 包内使用相对导入（`from .module import X`）

**原因**:
- ✅ 包可移植性：重命名包无需修改内部导入
- ✅ 明确层级关系：显式表达模块间依赖
- ✅ 避免命名冲突：不依赖全局命名空间
- ✅ 符合 PEP 328 规范

**问题修复**:
- 重命名 `src/io/` 为 `src/data_io/`（避免与标准库冲突）
- 启动方式改为 `python -m src.main`

#### 3. **JSON 作为轨迹数据格式**

**决策**: 使用 JSON 存储轨迹数据

**原因**:
- ✅ 人类可读：便于调试和手动编辑
- ✅ 跨平台：所有语言都支持
- ✅ 版本化友好：Git 可以追踪变更
- ✅ 扩展性：易于添加新字段

**替代方案**:
- ❌ Binary 格式：更快但不可读，不利于调试
- ❌ XML：冗长，解析复杂
- ❌ SQLite：过度设计，简单场景不需要数据库

#### 4. **分层模块化架构**

**决策**: 按职责划分模块（core/rendering/models/interactions）

**原因**:
- ✅ 职责分离：每个模块有明确边界
- ✅ 易于测试：可以独立测试每个模块
- ✅ 可扩展性：新功能可以在现有框架上添加
- ✅ 团队协作：不同开发者可以并行开发

**模块职责**:
```
core/       → 场景、相机、渲染器管理
rendering/  → 轨迹可视化（Ribbon、Tube）
models/     → 数据模型（Trajectory、TrajectoryPoint）
interactions/ → 用户交互（鼠标拾取、键盘）
algorithms/ → 几何算法（投影、贴合、平滑）
loaders/    → 文件加载（STL、JSON）
data_io/    → 数据导入导出
```

#### 5. **启动脚本封装**

**决策**: 提供 `run.sh` 脚本而非直接运行 Python 文件

**原因**:
- ✅ 隐藏复杂性：用户无需记住 `python -m src.main`
- ✅ 环境检查：自动验证虚拟环境和依赖
- ✅ 跨平台：可以创建对应的 `.bat` 脚本（Windows）
- ✅ 参数校验：提供友好的错误提示

## Known Limitations

### 1. **Python GIL 限制**

**问题**: Python 全局解释器锁（GIL）限制了多线程并行计算

**影响**:
- 复杂算法（如自动轨迹生成）无法利用多核 CPU
- 大规模轨迹计算可能阻塞 UI

**缓解方案**:
- 使用 NumPy 向量化操作（C 扩展无 GIL）
- 未来考虑 multiprocessing 或异步任务

### 2. **VTK 内存占用**

**问题**: VTK 对象（vtkPolyData）内存占用较大

**影响**:
- 超大模型（> 500 万面）可能导致内存不足
- 多轨迹场景的内存压力

**缓解方案**:
- LOD（细节层次）渲染
- 按需加载和卸载模型部分

### 3. **缺乏撤销/重做栈**

**问题**: 当前没有完整的操作历史管理

**影响**:
- 误操作后只能删除最后一条轨迹
- 无法回退到任意历史状态

**计划**:
- 实现 Command 模式的操作栈
- 保存操作历史到 JSON

### 4. **单线程渲染**

**问题**: VTK 渲染在主线程，阻塞用户输入

**影响**:
- 大模型渲染时界面卡顿
- 无法在渲染时操作

**计划**:
- 异步渲染管线
- 低分辨率预览 + 高质量最终渲染

### 5. **缺乏单元测试**

**问题**: 当前测试覆盖率不足

**影响**:
- 重构风险高
- 回归问题难以发现

**计划**:
- 为核心算法添加单元测试
- 集成 CI/CD 自动测试

---

**Document Version**: 1.0
**Last Updated**: 2025-10-28
**Status**: Draft
