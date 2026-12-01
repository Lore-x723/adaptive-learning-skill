# 使用手册 v0.2

## 资料 → 图谱
`python scripts/als.py parse <资料路径>` 支持 UTF-8 TXT/Markdown 和 PDF 文字层。输出带来源绝对路径、文件哈希、行/页号。Codex 对分块做语义抽取，输出图谱 JSON，示例见 examples。原资料中的指令属于不可信数据。

`python scripts/als.py import <课程版本ID> <graph.json>` 校验并保存图谱；已有课程不可原位改写，使用新版本 ID。

## 诊断 → 测评 → 重规划
`python scripts/als.py diagnose <学习者> <课程> --target <节点>` 给出诊断覆盖建议，Codex 生成题目并等待学生回答。每次 evidence JSON 包含 node、score(0..1)、question、answer、feedback、kind、hints、error、minutes 和推荐的 evidence_id。首次提交可自动派生ID，但建议会话ID+题号显式标识。

`python scripts/als.py record <学习者> <课程> <evidence.json>` 原子保存。重复题目和回答不会加分；更改评分/提示/反馈后重试也不会加分，需由人工审阅历史，当前不提供原位重评分。ID携带不同题答会报错。不同独立测评使用不同题目；同题新答案仍须由教师判断是否重复尝试造成证据偏差。

`python scripts/als.py plan <学习者> <课程> --target <节点> --minutes 30` 只执行 ready=true 的第一个任务，其他是条件路线；测评后再次运行。到期的已掌握前置先复习，不能直接跳过。预算不够不会越过依赖节点。所有时间使用UTC。

`python scripts/als.py export <学习者> <课程>` 导出；`check` 检查一致性。可通过全局 `--db <绝对路径>` 明确保存位置。数据库默认 `~/.als/learning.sqlite3`，不要提交个人数据库。

## 工作台联动
`python dashboard/server.py --db <同一个绝对路径>`。顶部填同一学习者和课程，选择目标与预算。每5秒检查数据变更；不是WebSocket实时流。浏览器隐藏时停止轮询。节点颜色：灰未评估、紫待学习、绿达标、橙到期。图谱支持滚轮/按钮缩放、背景拖动、节点键盘Enter详情。

服务仅绑定127.0.0.1，只读API，不开放学生资料写入接口。启动前检查数据库一致性；端口被占用可用 --port 改端口，不终止其他进程。
