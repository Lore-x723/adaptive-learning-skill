# 发布与维护

已发布版本见 [v0.2.0 标签](https://github.com/Lore-x723/adaptive-learning-skill/tree/v0.2.0)和[更新日志](../CHANGELOG.md)。主分支的构建状态见 [GitHub Actions](https://github.com/Lore-x723/adaptive-learning-skill/actions/workflows/tests.yml)。

## 发布检查

1. 安装 `requirements.txt`，运行 `python -m unittest discover -s tests -v` 和 `python scripts/doctor.py`。浏览器验收步骤见[验证说明](VALIDATION.md)。
2. 检查暂存和已提交内容。发布内容应只包含公开教材、合成答题示例与必要资产。个人数据库、测评导出、日志和密钥应保存在仓库之外。
3. 使用 `python scripts/package.py` 从 Git 克隆的当前提交打包。ZIP 写到克隆目录的上一级，归档目录固定为 `adaptive-learning-skill/`。脚本输出 SHA-256，便于核对分发包。
4. 更新版本时核对 [MIT License](../LICENSE)、更新日志、案例命令和主分支 CI，将标签指向通过检查的提交。

## 依赖许可

仓库代码及自编示例以 [MIT](../LICENSE) 发布。PDF 文本提取使用 BSD-3-Clause 的 [pypdf](https://github.com/py-pdf/pypdf/blob/main/pyproject.toml)，可选浏览器验收使用 Apache-2.0 的 [Playwright for Python](https://github.com/microsoft/playwright-python/blob/main/LICENSE) 和单独安装的浏览器。依赖不随源码归档分发。
