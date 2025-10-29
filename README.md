# STL轨迹编辑器

基于Python + VTK的3D轨迹可视化和编辑工具

## 功能特性

- ✅ 加载和显示STL三维网格模型
- ✅ 鼠标在模型表面投影绘制轨迹
- ✅ 带宽度的Ribbon轨迹渲染
- ✅ 实时调整轨迹宽度和贴合度
- ✅ 轨迹空间偏移（平移、法向偏移）
- ✅ JSON格式轨迹导入/导出

## 技术栈

- **Python**: 3.10+
- **VTK**: 9.3+ (3D可视化引擎)
- **NumPy**: 数值计算
- **PyQt5**: 用户界面框架

## 安装

### 1. 创建虚拟环境

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/macOS
# 或
venv\Scripts\activate  # Windows
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

## 使用方法

### 方法 1: 使用启动脚本（推荐）

```bash
./run.sh examples/sphere.stl
```

### 方法 2: 手动启动

```bash
source venv/bin/activate
python -m src.main examples/sphere.stl
```

**注意**: 必须使用 `python -m src.main` 而不是 `python src/main.py`，这是因为项目使用了相对导入。详见 `BUGFIX-2025-10-28-module-import.md`

## 项目结构

```
.
├── src/
│   ├── core/           # 核心渲染引擎（场景、相机、渲染器）
│   ├── loaders/        # STL文件加载器
│   ├── models/         # 数据模型（轨迹、网格）
│   ├── rendering/      # 轨迹渲染器
│   ├── interactions/   # 鼠标交互控制器
│   ├── algorithms/     # 投影、贴合算法
│   ├── data_io/        # 数据导入导出（重命名自io,避免与标准库冲突）
│   ├── ui/             # 用户界面组件
│   ├── utils/          # 工具函数
│   └── main.py         # 主程序入口
├── examples/           # 示例STL文件
├── data/               # 数据文件（轨迹等）
├── tests/              # 单元测试
├── run.sh              # 启动脚本
└── requirements.txt    # Python依赖
```

## 开发计划

- [x] 项目基础架构
- [x] STL文件加载和渲染
- [x] 鼠标表面投影
- [x] 轨迹绘制和渲染
- [x] 参数调整功能
- [x] 数据导入导出
- [ ] 用户界面（PyQt5）
- [ ] 轨迹编辑功能（插入、删除点）
- [ ] 多轨迹管理

## 重要文档

- [BUGFIX-2025-10-28-module-import.md](BUGFIX-2025-10-28-module-import.md) - 模块导入问题修复说明
- [USAGE.md](USAGE.md) - 详细使用指南

## 许可证

MIT License
