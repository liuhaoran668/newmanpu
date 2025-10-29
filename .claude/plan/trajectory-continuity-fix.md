# 轨迹连续性修复方案规划

## 已明确的决策

- **技术栈**：Python 3.10 + VTK + NumPy
- **核心组件**：
  - `SurfaceProjector`：负责将空间线段投影到网格表面
  - `TrajectoryPoint`：存储轨迹点（位置、法向量、切向量、所属三角面ID）
  - `RibbonGeometry`：将轨迹点序列转换为带状几何体
- **当前采样参数**：
  - `max_step = 2.0`（在 `SurfaceProjector` 构造函数中）
  - `min_distance = 2.0`（在 `TrajectoryEditor.main.py` 中作为最小采样距离）

---

## 整体规划概述

### 项目目标

**核心目标**：修复轨迹在球体模型上绘制时，与三角面片边缘相交处形成的锯齿状空洞问题，确保轨迹在任意位置都连续、平滑、无断线。

**预期成果**：
1. 轨迹在跨越三角面边界时保持视觉连续性
2. 绘制性能保持流畅（60fps以上）
3. 解决方案具有普遍适用性（不仅限于球体）

### 技术栈

- **编程语言**：Python 3.10
- **核心库**：
  - VTK (可视化工具包)：网格渲染、射线投影、几何处理
  - NumPy：数值计算、向量运算
- **架构模式**：MVC（Model-View-Controller）

### 主要阶段

1. **问题诊断与可视化阶段**（1-2小时）
   - 添加调试日志，分析采样点分布
   - 可视化三角面边界和采样点
   - 量化问题严重程度

2. **算法改进阶段**（3-5小时）
   - 实现自适应采样算法
   - 增强边界感知能力
   - 优化投影算法

3. **参数调优与测试阶段**（2-3小时）
   - 性能测试与优化
   - 边界情况验证
   - 用户体验测试

4. **验收与回归测试阶段**（1小时）
   - 功能验收
   - 性能验收
   - 视觉验收

---

## 详细任务分解

### 阶段 1：问题诊断与可视化

#### 任务 1.1：分析当前投影逻辑的断点问题

**目标**：深入理解为什么在三角面边界处会产生空洞

**问题根源分析**：
```python
# 当前代码：src/algorithms/projection.py 第102行
num_segments = max(1, int(np.ceil(length / self.max_step)))
```

**问题机制**：
1. **固定步长采样**：当前使用 `max_step=2.0` 的固定步长
2. **跨面跳跃**：当两个拾取点之间的直线距离为 `L`，如果 `L / max_step < 2`，则只有起点和终点
3. **投影失真**：中间插值点在空间中线性插值后，再投影到表面，可能跳过中间的三角面
4. **边界断裂**：如果轨迹路径跨越多个三角面，但采样点不够密集，中间部分不会被投影到正确的三角面上

**具体场景示例**：
```
情景：用户从点 A (cell_id=100) 拖动到点 B (cell_id=105)
- A 和 B 之间的欧氏距离为 3.5 单位
- 计算得到 num_segments = ceil(3.5/2.0) = 2
- 只会生成 1 个中间点（t=0.5）和终点 B
- 如果 A-B 路径实际经过 cell 100→101→102→103→104→105
- 那么 cell 101, 102, 103, 104 上的投影点会被遗漏
- 视觉上表现为锯齿状空洞
```

**输入**：
- 当前代码库（特别是 `projection.py` 和 `main.py`）
- 测试用球体模型

**输出**：
- 问题机制分析报告（本文档）
- 诊断日志代码

**涉及文件**：
- `/Users/luck/manpu/src/algorithms/projection.py`
- `/Users/luck/manpu/src/main.py`

**预估工作量**：30-60分钟

---

#### 任务 1.2：添加调试可视化功能

**目标**：创建可视化工具，实时显示采样点、三角面边界和投影路径

**具体实现**：
1. 添加 `debug` 模式标志到 `SurfaceProjector`
2. 在投影过程中记录每个采样点的信息（位置、cell_id、是否跨越边界）
3. 创建小球体标记采样点（使用 `vtkSphereSource`）
4. 用不同颜色区分：
   - 绿色：正常采样点
   - 红色：跨越三角面边界的采样点
   - 黄色：投影失败点
5. 添加三角面边界线框显示

**输入**：
- 当前场景渲染器
- 采样点数据

**输出**：
- 调试可视化代码（新增 `debug_visualizer.py` 模块）
- 修改后的 `projection.py`（添加 debug 输出）

**涉及文件**：
- 新建：`/Users/luck/manpu/src/utils/debug_visualizer.py`
- 修改：`/Users/luck/manpu/src/algorithms/projection.py`
- 修改：`/Users/luck/manpu/src/main.py`（添加快捷键切换 debug 模式）

**预估工作量**：1-2小时

---

#### 任务 1.3：量化问题严重程度

**目标**：统计分析空洞出现的频率和规律

**测试数据收集**：
1. 在球体不同位置绘制 20 条测试轨迹
2. 记录每条轨迹的统计信息：
   - 总采样点数
   - 跨越边界次数
   - 空洞长度占比
   - 最大空洞长度
3. 生成统计报告

**输入**：
- 测试轨迹数据
- 调试日志

**输出**：
- 问题统计报告（JSON/CSV 格式）
- 严重程度评估文档

**涉及文件**：
- 新建：`/Users/luck/manpu/tests/test_trajectory_continuity.py`
- 新建：`/Users/luck/manpu/docs/issue_analysis.md`

**预估工作量**：30-60分钟

---

### 阶段 2：算法改进阶段

#### 任务 2.1：方案对比分析

**目标**：详细对比三种技术方案的优劣

**方案 A：减小固定步长（最简单）**

**原理**：
```python
# 将 max_step 从 2.0 降低到更小的值
projector = SurfaceProjector(poly_data, max_step=0.5)
```

**优点**：
- ✅ 实现极简单（只需修改一个参数）
- ✅ 立即见效
- ✅ 不改变现有算法逻辑

**缺点**：
- ❌ 采样点数量暴增 4 倍（2.0→0.5）
- ❌ 性能下降显著（计算量 4 倍，内存占用 4 倍）
- ❌ 在平坦区域过度采样（浪费资源）
- ❌ 治标不治本（某些极端情况仍可能出现断点）

**性能影响**：
- 计算时间：增加 300%-400%
- 内存占用：增加 400%
- 渲染帧率：从 60fps 可能降至 15-20fps

**适用场景**：快速原型验证、小型模型

---

**方案 B：自适应步长 + 边界感知插值（推荐）**

**原理**：
1. **三角面边界检测**：检测相邻两个采样点是否属于不同三角面
2. **自适应细分**：当检测到跨面时，在该段进行加密采样
3. **曲率感知**：根据表面曲率动态调整采样密度

**算法伪代码**：
```python
def generate_segment_points_adaptive(start, end):
    points = []
    current = start

    while current != end:
        # 1. 尝试正常步长
        next_candidate = interpolate(current, end, max_step)
        projected = project_point(next_candidate)

        # 2. 检测是否跨越边界
        if projected.cell_id != current.cell_id:
            # 跨面了！进行二分细化
            refined = refine_crossing(current, projected, max_depth=3)
            points.extend(refined)
        else:
            # 正常情况
            points.append(projected)

        current = points[-1]

    return points

def refine_crossing(p1, p2, max_depth):
    """递归细化跨越边界的线段"""
    if max_depth == 0 or distance(p1, p2) < tolerance:
        return [p2]

    # 中点采样
    mid = interpolate(p1, p2, 0.5)
    mid_proj = project_point(mid)

    # 递归细化左右两段
    left = refine_crossing(p1, mid_proj, max_depth - 1)
    right = refine_crossing(mid_proj, p2, max_depth - 1)

    return left + right
```

**优点**：
- ✅ 精准解决边界问题（针对性强）
- ✅ 平坦区域保持稀疏采样（性能优）
- ✅ 只在必要时加密采样（高效）
- ✅ 适应不同网格密度

**缺点**：
- ⚠️ 实现复杂度中等（需要递归逻辑）
- ⚠️ 需要额外的边界检测逻辑
- ⚠️ 调试难度较高

**性能影响**：
- 计算时间：平均增加 50%-100%（仅在边界处）
- 内存占用：增加 50%-150%（取决于模型复杂度）
- 渲染帧率：保持 45-60fps

**适用场景**：生产环境、复杂模型、性能要求高

---

**方案 C：基于测地线的表面行走算法（最优质但最复杂）**

**原理**：
1. 不在 3D 空间直线插值，而是沿表面"行走"
2. 使用 Dijkstra 最短路径或梯度下降沿表面移动
3. 保证每个采样点都严格在网格表面上，且连续经过所有中间三角面

**算法流程**：
```python
def walk_on_surface(start, end, mesh):
    """沿表面行走生成路径"""
    path = [start]
    current_cell = start.cell_id
    target_pos = end.position

    while distance(path[-1].position, target_pos) > tolerance:
        # 1. 在当前三角面内向目标移动一小步
        next_pos = move_towards(path[-1].position, target_pos, step=0.5)

        # 2. 检查是否超出当前三角面
        if not is_inside_triangle(next_pos, current_cell):
            # 3. 找到跨越的边和相邻三角面
            neighbor_cell, boundary_point = find_crossing_edge(current_cell, next_pos)

            # 4. 添加边界点
            path.append(project_to_edge(boundary_point))
            current_cell = neighbor_cell
        else:
            # 5. 正常添加点
            path.append(TrajectoryPoint(next_pos, ...))

    path.append(end)
    return path
```

**优点**：
- ✅ 理论上最完美（100%连续性）
- ✅ 生成的轨迹最平滑
- ✅ 适合测地线计算、最短路径等高级功能

**缺点**：
- ❌ 实现极其复杂（需要拓扑遍历）
- ❌ 开发周期长（2-3天）
- ❌ 可能引入新的 bug
- ❌ 需要大量的边界情况处理

**性能影响**：
- 计算时间：增加 200%-500%（复杂度高）
- 内存占用：增加 100%-200%
- 渲染帧率：可能降至 30-45fps

**适用场景**：科研项目、需要精确测地线的场景

---

#### 任务 2.2：实现方案 B（推荐方案）

**目标**：实现自适应步长 + 边界感知插值算法

**详细设计**：

**2.2.1 新增边界检测函数**

```python
# 在 projection.py 中新增
def detect_cell_crossing(self, p1: TrajectoryPoint, p2: TrajectoryPoint) -> bool:
    """
    检测两点之间是否跨越三角面边界

    Args:
        p1: 起点
        p2: 终点

    Returns:
        True 如果跨越边界
    """
    if p1.cell_id is None or p2.cell_id is None:
        return False

    return p1.cell_id != p2.cell_id
```

**2.2.2 实现递归细化算法**

```python
def refine_segment_crossing(self,
                           p1: TrajectoryPoint,
                           p2: TrajectoryPoint,
                           depth: int = 0,
                           max_depth: int = 3) -> List[TrajectoryPoint]:
    """
    递归细化跨越边界的线段

    Args:
        p1: 起点
        p2: 终点
        depth: 当前递归深度
        max_depth: 最大递归深度（防止无限递归）

    Returns:
        细化后的点序列（不包含起点，包含终点）
    """
    from ..models.trajectory import TrajectoryPoint

    # 终止条件
    distance = np.linalg.norm(p2.position - p1.position)
    min_tolerance = self.max_step * 0.1  # 最小细分阈值

    if depth >= max_depth or distance < min_tolerance:
        return [p2]

    # 检查是否跨越边界
    if not self.detect_cell_crossing(p1, p2):
        return [p2]

    # 二分中点
    mid_pos_3d = 0.5 * (p1.position + p2.position)
    mid_projected = self.project_point(mid_pos_3d)

    if mid_projected is None:
        return [p2]

    mid_point = TrajectoryPoint(
        position=mid_projected[0],
        normal=mid_projected[1],
        cell_id=mid_projected[2]
    )

    # 递归细化两段
    left_points = self.refine_segment_crossing(p1, mid_point, depth + 1, max_depth)
    right_points = self.refine_segment_crossing(mid_point, p2, depth + 1, max_depth)

    return left_points + right_points
```

**2.2.3 修改主插值函数**

```python
def generate_segment_points(self,
                           start: 'TrajectoryPoint',
                           end: 'TrajectoryPoint') -> List['TrajectoryPoint']:
    """
    在起止轨迹点之间生成投影后的细分点（改进版）

    Args:
        start: 起点
        end: 终点

    Returns:
        中间点列表（包含终点，不包含起点）
    """
    if self.locator is None or self.poly_data is None:
        return [end]

    start_pos = np.asarray(start.position, dtype=np.float64)
    end_pos = np.asarray(end.position, dtype=np.float64)

    chord = end_pos - start_pos
    length = np.linalg.norm(chord)
    if length < 1e-8:
        return []

    # 初步分段
    num_segments = max(1, int(np.ceil(length / self.max_step)))
    from ..models.trajectory import TrajectoryPoint

    points: List[TrajectoryPoint] = []
    prev_point = start

    for idx in range(1, num_segments + 1):
        t = idx / num_segments
        candidate = (1.0 - t) * start_pos + t * end_pos
        projected = self.project_point(candidate)

        if projected is None:
            continue

        current_point = TrajectoryPoint(
            position=projected[0],
            normal=projected[1],
            cell_id=projected[2]
        )

        # 检测边界跨越
        if self.detect_cell_crossing(prev_point, current_point):
            # 需要细化！
            refined = self.refine_segment_crossing(prev_point, current_point)
            points.extend(refined)
        else:
            # 正常添加
            points.append(current_point)

        prev_point = points[-1] if points else current_point

    # 确保终点使用正确的法线和 cell_id
    if points and end.normal is not None:
        points[-1].normal = np.asarray(end.normal, dtype=np.float64)
    if points and end.cell_id is not None:
        points[-1].cell_id = int(end.cell_id)

    return points
```

**输入**：
- 原始 `projection.py` 文件
- 轨迹起止点

**输出**：
- 更新后的 `projection.py`（带边界感知）
- 单元测试脚本

**涉及文件**：
- 修改：`/Users/luck/manpu/src/algorithms/projection.py`（新增 3 个方法，修改 1 个方法）
- 新建：`/Users/luck/manpu/tests/test_projection_crossing.py`（单元测试）

**预估工作量**：2-3小时

---

#### 任务 2.3：添加曲率感知优化（可选增强）

**目标**：根据表面曲率动态调整采样密度

**原理**：
- 高曲率区域（如球体赤道）：增加采样密度
- 低曲率区域（平面）：减少采样密度

**实现**：
```python
def estimate_curvature(self, point: TrajectoryPoint) -> float:
    """
    估算点处的表面曲率（简化方法）

    使用相邻三角面法向量夹角估算
    """
    if point.cell_id is None:
        return 0.0

    cell = self.poly_data.GetCell(point.cell_id)
    # ... 获取相邻三角面
    # ... 计算法向量夹角
    # 返回曲率值（0-1）
    pass

def adaptive_max_step(self, curvature: float) -> float:
    """根据曲率动态调整步长"""
    base_step = self.max_step
    # 曲率越大，步长越小
    return base_step * (1.0 - 0.7 * curvature)
```

**输入**：
- 轨迹点
- 网格数据

**输出**：
- 曲率估算函数
- 自适应步长计算函数

**涉及文件**：
- 修改：`/Users/luck/manpu/src/algorithms/projection.py`（新增 2 个方法）

**预估工作量**：1-2小时（可选）

---

### 阶段 3：参数调优与测试阶段

#### 任务 3.1：性能基准测试

**目标**：对比优化前后的性能差异

**测试指标**：
1. **绘制响应时间**：从鼠标点击到轨迹显示的延迟
2. **帧率**：绘制过程中的 FPS
3. **内存占用**：轨迹对象的内存大小
4. **采样点密度**：每单位长度的平均点数

**测试场景**：
- 短轨迹（10-20 个点）
- 中轨迹（50-100 个点）
- 长轨迹（200+ 个点）
- 复杂路径（频繁跨面）

**输入**：
- 优化前代码（保存快照）
- 优化后代码

**输出**：
- 性能对比报告（表格 + 图表）
- 性能回归测试脚本

**涉及文件**：
- 新建：`/Users/luck/manpu/tests/benchmark_performance.py`
- 新建：`/Users/luck/manpu/docs/performance_report.md`

**预估工作量**：1-2小时

---

#### 任务 3.2：调优关键参数

**目标**：找到最优的参数配置

**待调优参数**：
1. **max_step**：基础采样步长（默认 2.0）
   - 测试范围：0.5, 1.0, 1.5, 2.0, 3.0
2. **max_depth**：边界细化的最大递归深度（建议 3）
   - 测试范围：1, 2, 3, 4
3. **min_tolerance**：最小细分阈值（建议 `max_step * 0.1`）
   - 测试范围：0.05, 0.1, 0.2, 0.3

**调优方法**：
- 网格搜索（Grid Search）
- 在球体模型上绘制标准测试轨迹
- 记录每组参数的：
  - 视觉连续性得分（人工评分 1-10）
  - 平均帧率
  - 平均采样点数

**输入**：
- 参数候选集
- 测试轨迹

**输出**：
- 最优参数配置
- 参数敏感性分析报告

**涉及文件**：
- 新建：`/Users/luck/manpu/tests/tune_parameters.py`
- 修改：`/Users/luck/manpu/src/algorithms/projection.py`（更新默认参数）

**预估工作量**：1-2小时

---

#### 任务 3.3：边界情况验证

**目标**：测试极端场景下的鲁棒性

**测试用例**：
1. **极小三角面**：网格密度极高的区域
2. **狭长三角面**：高宽比 > 10:1 的三角形
3. **退化三角面**：几乎共线的三顶点
4. **快速拖动**：用户高速移动鼠标
5. **锐角拐弯**：轨迹方向突变 > 120°
6. **重叠路径**：在同一位置反复绘制

**验证方法**：
- 自动化测试 + 人工测试
- 记录异常行为和 crash

**输入**：
- 极端场景测试数据

**输出**：
- 边界情况测试报告
- Bug 修复列表

**涉及文件**：
- 新建：`/Users/luck/manpu/tests/test_edge_cases.py`
- 可能修改：`/Users/luck/manpu/src/algorithms/projection.py`（修复发现的 bug）

**预估工作量**：1小时

---

### 阶段 4：验收与回归测试阶段

#### 任务 4.1：功能验收测试

**目标**：确认所有功能需求都已满足

**验收标准**：
- ✅ **连续性**：在球体任意位置绘制 50 条测试轨迹，0 条出现明显空洞
- ✅ **普遍性**：在不同模型（球体、立方体、不规则网格）上测试，均无断线
- ✅ **稳定性**：连续绘制 100 条轨迹，无崩溃、无内存泄漏

**测试流程**：
1. 在球体上沿经线绘制（最易出现跨面问题）
2. 在球体上沿纬线绘制
3. 在球体上绘制螺旋线
4. 导入其他 STL 模型重复测试

**输入**：
- 优化后的完整代码
- 多个测试模型

**输出**：
- 功能验收报告（通过/失败）
- 截图/录屏证据

**涉及文件**：
- 新建：`/Users/luck/manpu/tests/acceptance_test.py`
- 新建：`/Users/luck/manpu/docs/acceptance_report.md`

**预估工作量**：30分钟

---

#### 任务 4.2：性能验收测试

**目标**：确认性能指标符合要求

**验收标准**：
- ✅ **实时响应**：绘制延迟 < 50ms（20fps）
- ✅ **流畅度**：绘制过程中帧率 > 30fps
- ✅ **内存占用**：单条轨迹（100 点）< 1MB
- ✅ **扩展性**：场景中 10 条轨迹同时显示，帧率 > 30fps

**测试方法**：
- 使用 `cProfile` 进行性能分析
- 使用 `memory_profiler` 监控内存
- 使用 VTK 的帧率计数器

**输入**：
- 性能测试脚本
- 标准测试场景

**输出**：
- 性能验收报告
- 性能瓶颈分析（如果不达标）

**涉及文件**：
- 新建：`/Users/luck/manpu/tests/performance_acceptance.py`
- 新建：`/Users/luck/manpu/docs/performance_acceptance_report.md`

**预估工作量**：30分钟

---

#### 任务 4.3：视觉验收测试

**目标**：确认视觉效果符合预期

**验收标准**：
- ✅ **无锯齿**：轨迹边缘平滑，无明显锯齿
- ✅ **无空洞**：轨迹完全连续，无断线或空白
- ✅ **无闪烁**：绘制过程中轨迹稳定显示
- ✅ **自然过渡**：轨迹跨越三角面边界时过渡自然

**测试方法**：
- 人工视觉检查
- 截图对比（优化前 vs 优化后）
- 录制绘制过程视频

**输入**：
- 标准测试轨迹
- 对比基线（优化前截图）

**输出**：
- 视觉验收报告
- 对比截图/视频

**涉及文件**：
- 新建：`/Users/luck/manpu/docs/visual_acceptance_report.md`
- 新建：`/Users/luck/manpu/docs/screenshots/before_after_comparison.png`

**预估工作量**：30分钟

---

## 需要进一步明确的问题

### 问题 1：性能与质量的平衡点

在实际测试中，可能需要在"完美连续性"和"实时性能"之间找到平衡点。

**推荐方案**：

- **方案 A：质量优先**
  - `max_step = 1.0`，`max_depth = 3`
  - 优点：连续性最好，适合最终渲染
  - 缺点：实时绘制可能略有延迟

- **方案 B：性能优先**
  - `max_step = 2.0`，`max_depth = 2`
  - 优点：绘制流畅，适合快速草图
  - 缺点：偶尔可能出现微小间隙

- **方案 C：动态调整**
  - 绘制时使用 `max_step = 2.0`，保存时重新采样 `max_step = 0.5`
  - 优点：兼顾实时性和最终质量
  - 缺点：用户看到的和保存的略有差异

**等待用户选择**：
```
请选择您偏好的方案：
[ ] 方案 A - 质量优先（推荐用于精细建模）
[ ] 方案 B - 性能优先（推荐用于快速草图）
[ ] 方案 C - 动态调整（推荐用于通用场景）
```

---

### 问题 2：是否需要实现方案 C（表面行走算法）

方案 B 应该能解决 90% 以上的问题，方案 C 更复杂但理论上更完美。

**推荐方案**：

- **方案 A：仅实现方案 B**
  - 优点：开发快，风险低
  - 缺点：极端场景可能仍有微小问题

- **方案 B：先实现方案 B，预留方案 C 接口**
  - 优点：渐进式开发，可根据效果决定是否继续
  - 缺点：需要设计良好的抽象接口

**等待用户选择**：
```
请选择您偏好的方案：
[ ] 方案 A - 仅实现方案 B（推荐，快速见效）
[ ] 方案 B - 预留方案 C 接口（推荐，长期规划）
[ ] 其他方案：_______________
```

---

### 问题 3：调试可视化是否需要保留到生产版本

调试可视化功能对开发有帮助，但会增加代码复杂度。

**推荐方案**：

- **方案 A：保留为隐藏功能**
  - 通过快捷键（如 Shift+F12）切换
  - 优点：方便后续调试
  - 缺点：增加维护成本

- **方案 B：仅在开发版保留**
  - 使用环境变量控制（如 `DEBUG=1`）
  - 优点：生产版代码简洁
  - 缺点：用户报告问题时难以复现

**等待用户选择**：
```
请选择您偏好的方案：
[ ] 方案 A - 保留为隐藏功能（推荐）
[ ] 方案 B - 仅在开发版保留
[ ] 其他方案：_______________
```

---

## 风险评估

### 风险 1：性能回退

**风险描述**：边界细化算法可能导致采样点数量显著增加，影响实时性能。

**概率**：中等（40%）

**影响**：高（用户体验下降）

**缓解措施**：
1. 在任务 3.1 中严格监控性能指标
2. 如果性能不达标，立即回退到方案 A（减小固定步长）
3. 实现性能开关：用户可选择"质量模式"或"性能模式"

**回退方案**：
```python
# 在 main.py 中添加配置项
class TrajectoryEditor:
    def __init__(self):
        # 性能模式：max_step = 2.0, 不启用边界检测
        # 质量模式：max_step = 1.0, 启用边界检测
        self.quality_mode = False  # 默认性能模式
```

---

### 风险 2：递归深度导致的栈溢出

**风险描述**：在极端场景（如非常密集的网格或病态几何），递归细化可能触发深度限制或栈溢出。

**概率**：低（10%）

**影响**：高（程序崩溃）

**缓解措施**：
1. 严格限制 `max_depth`（建议不超过 4）
2. 添加 `min_tolerance` 阈值，强制终止递归
3. 添加异常捕获和降级处理：
```python
try:
    refined = self.refine_segment_crossing(p1, p2, max_depth=3)
except RecursionError:
    logger.warning("递归深度超限，使用简单插值")
    refined = [p2]  # 降级为简单插值
```

**回退方案**：
- 捕获异常后，退化为固定步长插值

---

### 风险 3：边界检测误判

**风险描述**：`detect_cell_crossing()` 可能因为 `cell_id` 为 `None` 或投影错误而误判。

**概率**：中等（30%）

**影响**：中（部分场景仍有空洞）

**缓解措施**：
1. 在投影失败时，使用几何方法判断（射线投射）
2. 添加容错逻辑：
```python
def detect_cell_crossing(self, p1, p2):
    # 检查 1：cell_id 是否有效
    if p1.cell_id is None or p2.cell_id is None:
        # 降级为距离判断
        return np.linalg.norm(p2.position - p1.position) > self.max_step

    # 检查 2：是否跨面
    if p1.cell_id != p2.cell_id:
        return True

    return False
```

**回退方案**：
- 无法判断时，保守策略：认为跨越边界，进行细化

---

### 风险 4：不同网格拓扑的兼容性

**风险描述**：算法在球体上有效，但在其他模型（如尖锐边缘、开放网格）上可能失效。

**概率**：中等（30%）

**影响**：中（限制适用范围）

**缓解措施**：
1. 在任务 3.3 中测试多种模型类型
2. 添加网格拓扑检查：
   - 是否为封闭网格
   - 是否存在退化三角形
   - 是否存在非流形边
3. 对不符合要求的网格给出警告

**回退方案**：
- 对于开放网格或非流形网格，禁用边界感知，使用简单固定步长

---

## 用户反馈区域

请在此区域补充您对整体规划的意见和建议：

```
用户补充内容：

1. 对技术方案的偏好（方案 A/B/C）：


2. 对性能与质量平衡的要求：


3. 需要支持的模型类型（除了球体外）：


4. 预期的开发时间限制：


5. 其他特殊需求或约束：


---

提交此文档后，我们将根据您的反馈开始实施。
```

---

## 附录

### A. 相关文件清单

**核心文件**：
- `/Users/luck/manpu/src/algorithms/projection.py` - 投影算法（主要修改）
- `/Users/luck/manpu/src/models/trajectory.py` - 轨迹数据模型
- `/Users/luck/manpu/src/rendering/trajectory_renderer.py` - 渲迹渲染
- `/Users/luck/manpu/src/interactions/surface_picker.py` - 表面拾取
- `/Users/luck/manpu/src/main.py` - 主程序入口

**新增文件**：
- `/Users/luck/manpu/src/utils/debug_visualizer.py` - 调试可视化工具
- `/Users/luck/manpu/tests/test_projection_crossing.py` - 单元测试
- `/Users/luck/manpu/tests/test_edge_cases.py` - 边界情况测试
- `/Users/luck/manpu/tests/benchmark_performance.py` - 性能测试
- `/Users/luck/manpu/tests/acceptance_test.py` - 验收测试
- `/Users/luck/manpu/docs/issue_analysis.md` - 问题分析报告
- `/Users/luck/manpu/docs/performance_report.md` - 性能报告
- `/Users/luck/manpu/docs/acceptance_report.md` - 验收报告

### B. 开发时间估算

| 阶段 | 任务 | 预估时间 | 累计时间 |
|------|------|----------|----------|
| 阶段 1 | 任务 1.1 - 问题诊断 | 0.5-1h | 1h |
| 阶段 1 | 任务 1.2 - 调试可视化 | 1-2h | 3h |
| 阶段 1 | 任务 1.3 - 量化分析 | 0.5-1h | 4h |
| 阶段 2 | 任务 2.1 - 方案对比 | 0.5h | 4.5h |
| 阶段 2 | 任务 2.2 - 实现方案 B | 2-3h | 7.5h |
| 阶段 2 | 任务 2.3 - 曲率优化（可选）| 1-2h | 9.5h |
| 阶段 3 | 任务 3.1 - 性能测试 | 1-2h | 11.5h |
| 阶段 3 | 任务 3.2 - 参数调优 | 1-2h | 13.5h |
| 阶段 3 | 任务 3.3 - 边界验证 | 1h | 14.5h |
| 阶段 4 | 任务 4.1 - 功能验收 | 0.5h | 15h |
| 阶段 4 | 任务 4.2 - 性能验收 | 0.5h | 15.5h |
| 阶段 4 | 任务 4.3 - 视觉验收 | 0.5h | 16h |

**总计**：约 12-16 小时（不包含任务 2.3）

### C. 技术术语表

- **采样点（Sampling Point）**：轨迹上的离散点
- **投影（Projection）**：将 3D 空间点映射到网格表面的最近点
- **三角面/Cell**：网格的基本单元，由 3 个顶点组成
- **cell_id**：三角面的唯一标识符
- **法向量（Normal）**：垂直于表面的单位向量
- **重心坐标（Barycentric Coordinates）**：三角形内点的权重表示
- **测地线（Geodesic）**：曲面上两点之间的最短路径
- **自适应采样（Adaptive Sampling）**：根据局部特征动态调整采样密度
- **边界跨越（Cell Crossing）**：轨迹从一个三角面进入相邻三角面

---

**文档版本**：v1.0
**创建日期**：2025-10-29
**最后更新**：2025-10-29
**作者**：Claude Code AI Agent
