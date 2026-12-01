# Adaptive Learning Skill · ALS v0.2

自适应学习引擎：以 Codex 为教学宿主，用可解释 Python 算法安排诊断、补习、测评、路径重规划与间隔复习。不需要额外购买模型 API。

在 v0.1 原项目上增量开发。Windows 与真实 Codex 会话验收尚未执行；提供可直接在本机执行的验收指令。演示使用**真实运行的引擎和 SQLite，但学习者答题证据是合成数据**，不构成真实教育效果验证。

## Windows 一键启动
安装 Python 3.10+ 并加入 PATH，解压后双击 `start.cmd`，或：
```powershell
.\start.cmd
```
访问 http://127.0.0.1:3000。默认创建独立 Demo 库 `~/.als/demo-v02.sqlite3`，重复运行不重复加分。端口冲突用 `.\start.cmd -Port 3001`。按 Ctrl+C 退出。

真实数据模式：
```powershell
$env:ALS_DB = 'C:\YourData\learning.sqlite3'
.\start.cmd -Real
```
不使用 `-Real` 就是演示模式。环境检测：`python scripts/doctor.py`。脚本不自动下载软件或修改全局环境，不提供 Codex 登录凭据。

## 跨平台快速运行
核心仅使用标准库。PDF 的可选依赖为 pypdf。
```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/als.py --db demo.sqlite3 demo
python scripts/als.py --db demo.sqlite3 check
python dashboard/server.py --db demo.sqlite3
```

## 安装与调用 Skill
在 Windows PowerShell 中，安装到已有项目：
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/install-skill.ps1 -ProjectPath C:\YourProject
```
也可把完整目录复制到 `<项目>/.agents/skills/adaptive-learning-skill`。安装脚本遇到已有目录会停止，先备份旧安装再升级；真实数据库默认在用户目录，不放在 Skill 目录。

在该项目打开 Codex，使用 `/skills` 检查发现情况，必要时重启。输入：
```text
$adaptive-learning-skill 我是 learner-01，用本 Skill 的
examples/linear-algebra/source.md 学习行列式，目标 determinant，有30分钟。
请先诊断，等待我的真实回答，测评后保存证据并重新规划。
```
[Windows 与 Codex 完整验收指令](docs/WINDOWS-CODEX-ACCEPTANCE.md) 包含发现、触发、教学、去重、联动和重启恢复步骤，状态明确为**待本机执行**。

## 演示两种学习基础
```sh
python scripts/als.py --db demo.sqlite3 plan demo-beginner determinants --target invertibility --minutes 60
python scripts/als.py --db demo.sqlite3 plan demo-advanced determinants --target invertibility --minutes 60
python scripts/als.py --db demo.sqlite3 plan demo-qm-beginner quantum-v1 --target stationary --minutes 90
python scripts/als.py --db demo.sqlite3 plan demo-qm-advanced quantum-v1 --target stationary --minutes 90
```
量子案例含复数、微积分、线性算符到波函数和定态的跨学科依赖。[完整教学流程与测评](examples/quantum-mechanics/lesson.md)。图谱来源指向自编讲义的真实行号，不冒充商业教材摘录。

## v0.2 改进
- 证据 ID + 内容哈希双重去重，SQLite 写锁和唯一约束阻止并发重复加分；复习请使用新变式题。
- 目标闭包内的已掌握到期知识直接纳入规划；前置复习通过后再推进后续。
- 校验节点类型、文本、目标、来源位置、边、数值范围；`check` 检查图谱、事件、状态一致性。
- SVG 交互知识图谱：依赖箭头、缩放、拖动、点击详情、颜色区分、点击设为目标。
- 学习目标、时间预算、动态路线刷新；每5秒检查数据库变化，测评由 Skill 写入后联动展示。
- PDF 两页真实文件端到端测试：文本、页码、SHA-256、来源持久化。

## 工作台
顶部指定学习者、课程、目标、分钟预算；七个视图展示真实数据库快照。刷新不会生成或评分答题。复习中心显示当前课程全部已排期知识；规划器只处理目标及其前置闭包，不跨课程混排。

![量子知识图谱（Demo）](assets/dashboard-quantum-graph.png)

[总览截图](assets/dashboard-overview.png) · [路径截图](assets/dashboard-path.png)

## 数据迁移与边界
首次打开 v0.1 数据库自动补建 evidence_keys 索引，保留旧记录与旧分数。升级前请备份 `.sqlite3` 文件。历史重复事件只报告 warning，**不会自动撤销已经虚高的掌握分**，避免破坏历史；要重新诊断时使用新的学习者ID。JSON 导出来自工作台或 CLI stdout，不提供任意 JSON 的反向导入。

去重是规范化题目+回答的确定性比较，不能识别语义改写；修改回答视为新证据，由 Skill 判断是否真为独立作答。评分仍由 Codex rubric 执行，不是自动理解题目的 Python 评分服务。掌握分与置信度是透明启发式，未经过教育标定。

PDF 为文字层解析，无 OCR。数学验证目前是精确有理数二阶行列式；无通用 SymPy 验证或 C 代码执行。复习算法为简化 SM-2 启发式，非完整 SM-2/FSRS。单机单用户工具，不对外提供多人服务；图谱可交互查看，不支持编辑。

[使用手册](docs/USER-GUIDE.md) · [架构与进度](docs/PLAN.md) · [算法](references/adaptive-algorithm.md) · [真实测试报告](docs/test-report.txt) · [浏览器验收](docs/browser-report.txt) · [展示材料](docs/presentation.md) · [发布说明](CHANGELOG.md)

## 官方依据与开源
2026-12-01 核对 https://agentskills.io/specification 与 https://developers.openai.com/codex/skills/ （当前跳转 https://learn.chatgpt.com/docs/build-skills）。name 与目录一致，YAML frontmatter、渐进式 references、可选 agents/openai.yaml。MIT。GitHub 发布所需文件已备齐，尚未创建或推送远程仓库。
