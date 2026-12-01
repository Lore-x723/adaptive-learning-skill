# GitHub 发布准备

已有 README 双语、MIT、CHANGELOG、.gitignore、测试、CI、截图与打包脚本。未创建/推送远程仓库，未发布Release。

发布前：运行 tests 与 doctor；备份数据库；确认仓库不含真实答题数据、凭据或私人教材；完成 Windows/Codex 验收并记录事实。然后可在用户选定的远程仓库提交并发布 v0.2.0，附件为 scripts/package.py 的输出。不要把本地zip存在等同 GitHub 已发布。

本轮验收：Linux Python 自动化与无头Chromium见日志；Windows及真人教学未执行。可选浏览器回归需要 Playwright 和浏览器，CI默认仅运行核心/PDF/HTTP测试。
