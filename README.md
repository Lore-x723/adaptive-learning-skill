# ALS — Adaptive Learning Skill

**自适应学习引擎**

[English](README_EN.md) · [v0.2.0](https://github.com/Lore-x723/adaptive-learning-skill/tree/v0.2.0) · [MIT](LICENSE)

[![ALS tests](https://github.com/Lore-x723/adaptive-learning-skill/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Lore-x723/adaptive-learning-skill/actions/workflows/tests.yml)

ALS 面向大学生自主学习。遇到较难的教材或主题时，它根据知识依赖图和已记录的答题证据，找出需要补习的前置知识，在给定时间内规划下一步，并在测评后重新规划。跨会话恢复时，学习者可以继续使用本地保存的状态和复习安排。

## 核心功能

| 功能 | v0.2 的实现 |
| --- | --- |
| Agent Skills 工作流 | Codex 按 [SKILL.md](SKILL.md) 组织资料解析、诊断、教学、逐题测评和反馈。 |
| 资料与前置知识 | Python 提取 Markdown/TXT 行号或 PDF 文字层页码及文件哈希。Codex 基于资料拟定图谱，Python 校验有向无环图（DAG）及前置依赖。 |
| 证据驱动的学习状态 | 按学习者和课程保存掌握度、置信度与答题历史。证据 ID 和规范化题答指纹用于重试去重，SQLite 事务原子保存事件和状态。 |
| 路径与复习 | 根据诊断、目标、前置通过情况、到期复习和分钟预算生成路径。当前可执行任务与后续条件任务均可查看。 |
| 本地学习工作台 | 七个视图覆盖总览、图谱、路径、诊断、测评、复习和档案。交互图谱支持缩放、平移和节点详情，工作台每五秒检查 SQLite 数据变化。 |

## 项目展示

截图来自实际运行的工作台，答题记录使用合成 Demo 数据。工作台界面目前为中文。

**学习总览** · 查看状态和当前可执行任务。

![ALS 学习总览](assets/dashboard-overview.png)

**自适应学习路径** · 查看任务顺序、用时和前置条件。

![ALS 自适应学习路径](assets/dashboard-path.png)

**交互式知识图谱** · 查看量子力学的先修关系、掌握状态和节点详情。

![ALS 量子力学知识图谱](assets/dashboard-quantum-graph.png)

## 技术架构

```mermaid
flowchart LR
    U["用户资料、目标与答题"] --> A["Codex Agent Skills 工作流"]
    A --> L["大模型：语义提取、教学、评分"]
    L --> P["Python：DAG 校验、状态更新、决策"]
    P <--> S[("本地 SQLite")]
    S --> D["只读 HTTP 工作台"]
    P -->|"可执行任务与理由"| A
```

Codex 解释材料、出题并按规则给出评分证据。Python 接收结构化输入，确定性地计算掌握更新、去重、依赖顺序、时间预算和复习日期。引擎、CLI 和工作台可以独立运行，无需额外的模型 API 密钥。交互式教学需要支持 Agent Skills 且可调用本地脚本的 Codex 环境。

## 核心算法

- **DAG 与规划**：校验图谱并求目标及其全部前置节点。按拓扑顺序和优先级选择任务，核验分钟预算，测评写入后重新规划。
- **掌握度与置信度**：未评估节点保留未知状态。答题分和提示数更新掌握度，独立证据累积形成启发式置信度。当前阈值为掌握度至少 75/100 且置信度至少 0.6。
- **证据去重**：按学习者及课程核验显式证据 ID，按节点比较 Unicode 和空白规范化后的题答指纹。同一笔事务处理并发重试和状态更新。
- **间隔复习**：使用受 SM-2 启发的简化调度。目标依赖链上到期的前置节点会回到路径。

公式、优先级和历史数据迁移规则见[算法说明](references/adaptive-algorithm.md)。

## 快速开始

需要 Git 和 Python 3.10+。以下为 Windows PowerShell、macOS 和 Linux 通用的 Python 入口。命令中的 `python` 可替换为系统上的 `python3`。依赖文件中的 `pypdf` 用于 PDF 支持及对应测试。

```sh
git clone https://github.com/Lore-x723/adaptive-learning-skill.git
cd adaptive-learning-skill
python -m pip install -r requirements.txt
python scripts/doctor.py
python scripts/als.py --db als-demo.sqlite3 demo
python scripts/als.py --db als-demo.sqlite3 plan demo-beginner determinants --target determinant --minutes 30
python dashboard/server.py --db als-demo.sqlite3
```

启动后打开 [127.0.0.1:3000](http://127.0.0.1:3000)。Windows 也可双击 `start.cmd` 或在 PowerShell 执行 `.\start.cmd`，该入口使用独立 Demo 库。自动化测试使用 `python -m unittest discover -s tests -v`。

**在 Codex 中使用。** 将仓库克隆到目标工作区下的 `.agents/skills/adaptive-learning-skill`，再从目标工作区打开 Codex。已有克隆的 Windows 用户可运行 `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/install-skill.ps1 -ProjectPath <工作区路径>`。在 Codex 中输入 `$adaptive-learning-skill`，提供教材、目标和时间预算，例如「用仓库里的行列式案例，先诊断前置知识，我有 30 分钟」。详见[安装和使用手册](docs/USER-GUIDE.md)。

## 教学案例

先运行上面的 `demo`，然后用同一个目标和预算对比学习者。可在工作台直接切换，也可运行 `python scripts/als.py --db als-demo.sqlite3 plan <学习者> <课程> --target <目标> --minutes <预算>`。

| 案例 | 课程 / 目标 / 预算 | 前置基础不足 | 已有前置证据 |
| --- | --- | --- | --- |
| [线性代数：行列式](examples/linear-algebra/source.md) | `determinants` / `determinant` / 30 分钟 | `demo-beginner` 先补有理数运算 | `demo-advanced` 从二阶行列式开始 |
| [量子力学：波函数与定态](examples/quantum-mechanics/lesson.md) | `quantum-v1` / `stationary` / 90 分钟 | `demo-qm-beginner` 先处理复数模平方等数学前置 | `demo-qm-advanced` 从波函数与概率开始 |

## 测试与验证

- Windows / Python 3.14 本机回归测试 29 项通过，0 跳过。无头 Edge 浏览器验收也通过。
- GitHub Actions 在 Ubuntu 和 Windows 上运行 Python 3.10、3.12 测试矩阵。当前 `main` 状态见上方徽章。
- [验证范围与复现步骤](docs/VALIDATION.md)记录了测试内容。macOS 和真实 Codex 教学闭环尚未验证。

## 项目状态和技术限制

ALS v0.2 为面向本地单用户场景的 MVP。掌握度和置信度是启发式指标，尚未经过教育评估标定。开放题评分和语义抽取需要人工核验。PDF 只支持文字层，扫描件需要外部 OCR。证据去重覆盖规范化文本，语义改写与历史重复分值回算超出当前范围。复习采用简化调度，工作台仅供本机使用，跨课程档案聚合尚未实现。尚未验证真实学习效果。

后续优先补齐真实 Codex 教学闭环和 macOS 验收，扩充可追溯案例，并评估评分一致性和学习指标的有效性。[路线图](docs/ARCHITECTURE.md)

## 规范、许可与贡献

项目参考 Agent Skills Specification 和 OpenAI Skills 官方开发规范，采用标准化 Skill 目录、YAML frontmatter、按需加载参考资料和模块化脚本。[Agent Skills Specification](https://agentskills.io/specification) · [OpenAI Skills 开发文档](https://learn.chatgpt.com/docs/build-skills)

本项目采用 MIT License，欢迎提交问题、功能建议和 Pull Request。[MIT License](LICENSE) · [Issues](https://github.com/Lore-x723/adaptive-learning-skill/issues) · [Pull Requests](https://github.com/Lore-x723/adaptive-learning-skill/pulls) · [更新日志](CHANGELOG.md)
