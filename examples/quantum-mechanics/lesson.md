# 可复现教学闭环：波函数与薛定谔方程

先导入 quantum-v1；目标 stationary，预算建议90分钟。教材为本目录自编 source.md，所有节点可溯源到行。无需额外 API。

## 初始诊断与评分要点（教师侧，不一次向学生暴露答案）
1. complex 概念/计算：z=1+i，z²与|z|²分别多少？答：2i与2；混用标 misconception。
2. calculus 应用：常密度 ρ=1/L 在 [0,L/2] 的概率？答1/2；不会积分标 application。
3. linear 推导：说明微分算符为何是线性的？答使用导数加法与常数倍法则。
4. wavefunction 概念：ψ是概率还是概率幅？答概率幅，概率密度是模平方。
5. schrodinger 迁移：势能随时间改变时还能直接使用固定 E 的定态分离吗？答一般不能；必须检查条件。

每题独立生成 evidence_id，例如 qm-session01-q1。将真实回答、rubric得分、提示数和反馈交给 record，不用样例答案冒充学生回答。

## 分层教学
数学不足者：复数模平方 → 微积分 → 概率解释 → 归一化；补充线性算符后才进入方程。
数学基础已通过多次独立测评者：从波函数开始；初始单次正确不得跳过所有前置。

wavefunction 从区间概率解释开始，再问学生密度与概率的量纲区别。出错时用均匀分布类比并指出波函数可为复数、类比有限。normalization 逐步推导 |A|²L=1，让学生自己解 A。
schrodinger 分别识别时间变化、动能项、势能项，不直接跳到求解。stationary 推导将分离变量代回原方程，并说明 V 与 t 无关的条件。

## 阶段测试
- 归一化计算：区间长度由 L 改为4L，常量幅值应变为原来的1/2（同相位约定）。
- 推导：代入 ψ=φexp(-iEt/ℏ)，得到 Hφ=Eφ。
- 迁移：若波函数乘全局相位 exp(iθ)，概率是否变化？不变，需解释模平方。
记录新题真实证据；plan 重规划；export 核对 before/after 与复习日期。工作台选同一课程、目标和学习者观察数据联动。

## 演示对比
`python scripts/als.py --db demo.sqlite3 demo` 会同时创建 quantum-v1。分别运行：
`python scripts/als.py --db demo.sqlite3 plan demo-qm-beginner quantum-v1 --target stationary --minutes 90`
`python scripts/als.py --db demo.sqlite3 plan demo-qm-advanced quantum-v1 --target stationary --minutes 90`
所有预置回答为合成证据，仅展示工程行为。
