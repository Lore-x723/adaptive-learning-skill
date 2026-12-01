# 验证范围与复现

| 范围 | 验证结果 |
| --- | --- |
| 自动化回归 | Windows / Python 3.14 实测 29 项通过、0 跳过。覆盖图谱、诊断与规划、存储与并发去重、PDF 页码溯源、HTTP 数据联动。 |
| Windows 本机 | 验证了 Unicode 路径下的 SQLite、PowerShell 项目级安装、Demo 路径和本地工作台。使用 `start.cmd -Real` 打开显式指定的合成 Demo 库。安装后的目录通过 Agent Skills 参考校验器。 |
| 浏览器 | Windows 上用无头 Edge 验证七个视图、SVG 节点与连线、缩放、目标选择、预算、测评写入后自动刷新，以及 390px 宽度下无横向溢出。 |
| GitHub Actions | Ubuntu 和 Windows 矩阵覆盖 Python 3.10 与 3.12。结果见 [ALS tests](https://github.com/Lore-x723/adaptive-learning-skill/actions/workflows/tests.yml)。 |
| 待验证 | macOS、Codex 实际发现和真人教学闭环，以及真实学习效果。 |

截图来自工作台和合成 Demo 数据。掌握度、置信度与路径差异展示了引擎行为。真人教学效果需要独立评估。

## 自动化回归

```sh
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
python scripts/doctor.py
```

安装 `requirements.txt` 后运行 PDF 集成测试。未安装 `pypdf` 时，该测试会跳过。

## 浏览器验收

```sh
python -m pip install playwright
python -m playwright install chromium
python tests/browser_acceptance.py
```

脚本使用临时合成数据库，把截图和简要报告写入本地 `.als-artifacts/browser/`。可通过 `ALS_CHROMIUM` 指定已有 Chromium 兼容浏览器。更多本机步骤见[桌面与 Codex 验收](WINDOWS-CODEX-ACCEPTANCE.md)。
