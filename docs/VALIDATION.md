# v0.2 验证记录

日期：2026-12-01。环境：Linux，Python 3.12.14，SQLite 3.53.1；可选 pypdf 已安装。

- `python -m unittest discover -s tests -v`：29项通过，0跳过。原始输出 test-report.txt。
- `python tests/browser_acceptance.py`：通过。实际系统Chromium，无头模式；详细范围 browser-report.txt。
- `python scripts/als.py --db <Demo库> check`：ok=true，issues=[]，warnings=[]。
- Skill/README本地链接检查：通过。
- Windows真实执行：未执行。
- PowerShell安装/启动脚本实机执行：未执行，提供 WINDOWS-CODEX-ACCEPTANCE.md。
- Codex实际发现、触发与真人教学闭环：未执行，提供本机验收提示词。
- GitHub Actions矩阵：已配置，尚未在GitHub执行；不将其作为Windows测试结果。

截图是本轮运行引擎并创建SQLite Demo后由浏览器捕获。答题证据为合成数据；没有真人测试、效率提升或用户量结论。

升级保留旧数据库历史掌握分；历史重复只警告，不自动回算。完整发布前应备份个人数据库并完成本机验收。
