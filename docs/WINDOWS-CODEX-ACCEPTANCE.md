# Windows 与 Codex 实机验收（待用户本机执行）

当前 Linux 测试不等同本页验收通过。请使用含空格和中文的路径解压，PowerShell 执行：

```powershell
cd 'C:\Users\你的用户名\Desktop\ALS 项目\adaptive-learning-skill'
python scripts/doctor.py
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v 2>&1 | Tee-Object windows-tests.txt
.\start.cmd
```

浏览器访问 localhost:3000，切换 Demo 学习者，检查目标、预算、图谱缩放、节点详情、路线。Ctrl+C退出，重新启动确认数据仍在。可用 `.\start.cmd -Port 3001` 换端口；`-Real` 读取实际 ALS_DB 或默认个人数据库，不生成 Demo。

## Skill 安装与发现
```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/install-skill.ps1 -ProjectPath C:\YourProject
cd C:\YourProject
codex
```

若使用 IDE 扩展则在该项目打开 Codex；先 `/skills` 查看名称，未发现时重启。已有安装目录不会自动覆盖，需先手动备份移走。

## 真人教学闭环验收提示词
将下列内容直接发给本机 Codex：

> 使用 $adaptive-learning-skill。我是 acceptance-01，目标 determinant，有30分钟。使用 Skill 内 examples/linear-algebra/source.md，课程 acceptance-la-v1。先解析来源并导入，按前置出一题等待我回答。不要代替我回答。每次真实回答按 rubric 写证据，evidence_id 使用 acceptance-session01-qN，原子保存后重新规划。请告诉我数据库绝对路径，让工作台使用同一路径；不生成虚构答题历史。

1. 记录 Codex 是否发现/触发，以及首个诊断问题；实际回答并检查反馈、来源、score/confidence。
2. 让 Codex 原样重新提交同一 evidence，确认 duplicate=true，before/after、attempts和事件数不再变化。
3. 使用 `start.cmd -Real`，环境变量 ALS_DB 指向上述路径；顶部设置 acceptance-01 与 acceptance-la-v1，目标 determinant。观察5秒内更新。
4. 换一道新题答错，确认事件增加和分数合理更新；不要为了“通过”人为要求模型评分正确。
5. 关闭 Codex 后重新进入，请求 export 与继续学习；核对状态与历史保留。
6. 量子案例用 quantum-v1，目标 stationary，读取 examples/quantum-mechanics/lesson.md 执行诊断与阶段测评。

保存 Windows版本、Python/Codex版本、测试日志、真实会话记录和截图。验收结论按“通过/失败/未执行”逐项记录，勿把自动化模拟当作真人效果。
