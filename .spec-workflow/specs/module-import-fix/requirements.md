# Requirements Document: Module Import Fix

## Introduction

本规格文档记录了 STL 轨迹编辑器项目中 Python 模块导入问题的修复需求。该问题阻塞了项目的正常启动，属于**P0 级别的阻塞性 Bug**。

**问题概述**:
- 项目无法启动，出现模块导入错误
- 两个根本原因：命名空间冲突 + 相对导入配置错误
- 影响所有用户的基本使用

**修复价值**:
- 恢复项目可用性（从无法运行 → 正常运行）
- 提升项目的可维护性和可移植性
- 建立符合 Python 最佳实践的导入规范

## Alignment with Product Vision

### 与产品目标的关系

根据 `product.md`，本项目的核心原则包括：

1. **直观优先**: 用户应该能够快速上手
   - ✅ **对齐**: 无法启动的项目无法实现"直观"
   - ✅ **修复后**: 一键启动 `./run.sh`

2. **模块化设计**: 代码应该易于理解和扩展
   - ✅ **对齐**: 正确的导入结构是模块化的基础
   - ✅ **修复后**: 清晰的包层级，符合 SOLID 原则

3. **性能至上**: 3D 应用必须流畅
   - ⚠️ **相关性**: 导入问题不影响性能，但影响可用性

### 技术债务清理

该修复属于**技术债务清理**，为未来功能开发奠定稳固基础：
- 正确的导入结构便于添加新模块
- 避免未来出现类似的命名冲突
- 建立清晰的代码组织规范

## Requirements

### Requirement 1: 解决命名空间冲突

**User Story**: 作为**项目维护者**，我希望**模块名称不与Python标准库冲突**，以便**项目可以正常启动和运行**。

#### 问题描述

当前 `src/io/` 目录与 Python 内置 `io` 模块冲突，导致以下错误：

```
AttributeError: partially initialized module 'io' has no attribute 'open'
(most likely due to a circular import)
```

**根本原因**:
- Python 导入机制优先查找当前目录
- `src/io/` 遮蔽了标准库的 `io` 模块
- `pathlib.Path` 内部使用 `io.open()`，但找到的是项目的 `io/` 目录

#### Acceptance Criteria（验收标准）

1. **WHEN** Python 导入 `pathlib` 或其他使用 `io` 的标准库模块 **THEN** 系统 **SHALL** 使用标准库的 `io` 模块，而不是项目的 `io/` 目录

2. **IF** 项目包含与标准库同名的目录 **THEN** 系统 **SHALL** 使用不冲突的替代名称（如 `data_io`, `file_io`, `io_utils`）

3. **WHEN** 项目启动 **THEN** 系统 **SHALL** 成功导入所有模块，无 `AttributeError` 或 `ModuleNotFoundError`

#### Solution

- **重命名**: `src/io/` → `src/data_io/`
- **更新导入**: `from io.trajectory_io` → `from data_io.trajectory_io`
- **语义更清晰**: `data_io` 明确表示"数据输入输出"

---

### Requirement 2: 统一相对导入

**User Story**: 作为**开发者**，我希望**包内使用相对导入**，以便**包可以独立移动和重命名，无需修改内部导入**。

#### 问题描述

当前 `src/main.py` 使用绝对导入，但其他模块（如 `rendering/`）使用相对导入，导致以下错误：

```
ImportError: attempted relative import beyond top-level package
```

**根本原因**:
- `python src/main.py` 方式运行时，Python 将 `src/` 添加到 `sys.path`
- `src/main.py` 成为顶层脚本，无父级包
- `rendering/trajectory_renderer.py` 中的 `from ..models` 失败（无父级）

#### Acceptance Criteria（验收标准）

1. **WHEN** 在包内的任何模块 **THEN** 所有导入 **SHALL** 使用相对导入形式（`.` 或 `..`）

2. **IF** 模块 A 依赖同级模块 B **THEN** 使用 `from .module_b import X`

3. **IF** 模块 A 依赖上级模块 B **THEN** 使用 `from ..module_b import X`

4. **WHEN** 启动应用 **THEN** 系统 **SHALL** 使用 `python -m src.main` 而非 `python src/main.py`

5. **WHEN** 包被重命名（如 `src` → `app`）**THEN** 内部导入 **SHALL** 无需修改即可工作

#### Solution

**修改前**（绝对导入）:
```python
from loaders.stl_loader import STLLoader
from core.scene import Scene
from models.trajectory import Trajectory
```

**修改后**（相对导入）:
```python
from .loaders.stl_loader import STLLoader
from .core.scene import Scene
from .models.trajectory import Trajectory
```

---

### Requirement 3: 提供便捷的启动方式

**User Story**: 作为**用户**，我希望**有简单的启动命令**，以便**无需记忆复杂的Python模块语法**。

#### 问题描述

用户需要记住 `python -m src.main` 语法，容易出错。

#### Acceptance Criteria（验收标准）

1. **WHEN** 用户运行 `./run.sh <file>` **THEN** 系统 **SHALL** 自动处理虚拟环境激活和模块启动

2. **WHEN** 用户未提供参数 **THEN** 脚本 **SHALL** 显示友好的使用说明和示例文件列表

3. **WHEN** 虚拟环境不存在 **THEN** 脚本 **SHALL** 提示用户如何创建虚拟环境

4. **WHEN** 文件不存在 **THEN** 脚本 **SHALL** 显示清晰的错误消息

#### Solution

创建 `run.sh` 脚本：
```bash
#!/bin/bash
# 1. 检查虚拟环境
# 2. 激活虚拟环境
# 3. 验证参数和文件
# 4. 使用 python -m src.main 启动
```

---

### Requirement 4: 更新文档和使用指南

**User Story**: 作为**新用户**，我希望**文档准确反映最新的使用方式**，以便**能够快速上手项目**。

#### Acceptance Criteria（验收标准）

1. **WHEN** 用户阅读 `README.md` **THEN** 文档 **SHALL** 包含正确的启动命令（`./run.sh` 或 `python -m src.main`）

2. **WHEN** 用户查看项目结构 **THEN** 文档 **SHALL** 显示 `data_io/` 而非 `io/`，并说明重命名原因

3. **WHEN** 开发者需要理解导入问题 **THEN** 系统 **SHALL** 提供详细的技术文档（`BUGFIX-*.md`）

4. **WHEN** 用户遇到导入错误 **THEN** 文档 **SHALL** 提供故障排除指南

#### Solution

- 更新 `README.md`: 添加启动方式说明
- 创建 `BUGFIX-2025-10-28-module-import.md`: 详细技术文档
- 更新项目结构图: 反映 `data_io/` 重命名

---

## Non-Functional Requirements

### Code Architecture and Modularity

#### 单一职责原则（SRP）
- ✅ **模块重命名**: `data_io/` 更清晰地表达"数据IO"职责
- ✅ **导入隔离**: 每个包通过 `__init__.py` 明确导出公共API

#### 依赖管理
- ✅ **相对导入**: 减少包间的硬编码依赖
- ✅ **无循环依赖**: `models/` 不依赖其他模块，位于依赖树底层

#### 明确接口
- ✅ **`__init__.py`**: 定义每个包的公共接口
  ```python
  # src/models/__init__.py
  from .trajectory import Trajectory, TrajectoryPoint
  __all__ = ["Trajectory", "TrajectoryPoint"]
  ```

### Performance

- **启动时间**: 导入修复不应显著影响启动性能（< 3 秒）
- **内存占用**: 相对导入不增加额外内存开销
- **运行时性能**: 导入方式对运行时性能无影响（仅在启动时生效）

### Security

- **代码注入防护**: 避免使用 `eval()` 或动态导入不受信任的模块
- **路径遍历**: 确保文件加载时验证路径合法性
- **命名空间隔离**: 通过正确的导入避免意外覆盖标准库

### Reliability

- **错误处理**: 启动脚本应捕获常见错误并提供友好提示
- **回退机制**: 如果模块导入失败，应显示清晰的错误信息和修复建议
- **一致性**: 确保所有环境（开发/生产/测试）使用相同的导入方式

### Usability

- **学习曲线**: 新用户应能在 5 分钟内成功启动项目
- **错误提示**: 所有错误信息应包含可操作的修复建议
- **文档完整性**: 100% 的使用场景都有文档覆盖

### Maintainability

- **代码可读性**: 相对导入明确表达模块间的层级关系
- **重构友好**: 包重命名时无需修改内部导入
- **测试便利**: 模块可以独立导入和测试

### Compatibility

- **Python 版本**: 支持 Python 3.10, 3.11, 3.12
- **操作系统**: macOS, Linux, Windows 均使用相同的导入逻辑
- **虚拟环境**: venv, conda, virtualenv 均兼容

---

## Out of Scope（超出范围）

以下内容**不在**本次修复范围内：

1. ❌ 重构整个项目结构
2. ❌ 迁移到其他包管理工具（如 Poetry）
3. ❌ 实现热重载或自动重启
4. ❌ 优化导入性能
5. ❌ 添加单元测试（虽然建议，但不是本次修复的一部分）

---

## Success Metrics

### 修复验证

- [ ] 项目可以使用 `python -m src.main` 成功启动
- [ ] 项目可以使用 `./run.sh` 成功启动
- [ ] 所有模块导入无错误
- [ ] 文档已更新并准确

### 质量指标

- **修复文件数**: 2 个（`src/main.py` + 目录重命名）
- **修改行数**: < 10 行
- **测试通过率**: 100%（如果有测试）
- **文档完整度**: 100%

### 用户体验

- **首次启动成功率**: 100%（在遵循文档的情况下）
- **错误提示清晰度**: 用户评分 > 8/10
- **文档查找时间**: < 2 分钟

---

**Document Version**: 1.0
**Created**: 2025-10-28
**Status**: Completed (Post-Mortem Spec)
**Related Documents**:
- `BUGFIX-2025-10-28-module-import.md` - 详细技术文档
- `.spec-workflow/steering/structure.md` - 项目结构规范
