# 架构与路线图

ALS 由 Codex 教学工作流、本地 Python 决策引擎、SQLite 和只读工作台组成。架构图见[项目首页](../README.md)。

| 模块 | 职责 |
| --- | --- |
| [Skill](../SKILL.md) | 组织来源核验、图谱拟定、前置诊断、教学、逐题评分及反馈。 |
| [资料解析](../scripts/document_parser.py) / [知识图谱](../scripts/knowledge_graph.py) | 保留来源哈希和行页定位，检查节点、依赖和环。课程更新使用新版本 ID。 |
| [诊断](../scripts/assessment.py) / [学习者模型](../scripts/learner_model.py) | 选择诊断覆盖范围，为二阶有理数行列式提供精确校验，更新掌握度与证据置信度。 |
| [路径](../scripts/adaptive_engine.py) / [复习](../scripts/review_scheduler.py) | 在前置与时间约束下规划，按答题表现安排下次复习。详见[算法说明](../references/adaptive-algorithm.md)。 |
| [存储](../scripts/storage.py) | 将事件和学习状态写入同一 SQLite 事务，检查重试、冲突和数据一致性。 |
| [CLI](../scripts/als.py) / [工作台](../dashboard/server.py) | CLI 提供写入与查询入口。工作台通过回环地址的只读 HTTP 接口展示状态，支持导出快照。 |

一个课程版本的图谱可供多名学习者使用。状态和答题历史按学习者及课程版本组织。Skill 和工作台应打开同一数据库。答题记录、解析输出及导出的快照可能包含原始文本和本机路径，应保存在个人工作区。

## 路线图

- 在真实 Codex 会话中验证 Skill 发现、持续测评、会话恢复和工作台联动。
- 在 macOS 上验证安装、CLI、浏览器和工作台联动。
- 增加可追溯的教材案例，完善跨课程图谱复用与学习档案。
- 用经同意收集的证据评估评分一致性、掌握度指标和复习策略。
