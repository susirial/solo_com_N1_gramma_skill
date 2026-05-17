---
name: n1-grammar-study
description: 面向 JLPT N1 语法学习、讲解、辨析、复习与进度跟踪的专用 Skill。用户提到学习 N1 语法、讲解某个 N1 句型、比较近义语法、安排复习、查看已学或待复习语法点时使用。不用于翻译、会话陪练、词汇背诵、听力训练、阅读精讲、作文批改或非 N1 语法任务。
---

# N1 Grammar Study

## Skill Goal

本 Skill 只负责 JLPT N1 语法学习工作流，帮助用户完成以下任务：

- 学习单个 N1 语法点
- 对近义 N1 语法进行辨析
- 在未指定语法点时推荐新学、复习或薄弱强化内容
- 记录并更新学习状态，回答已学、未学、待复习、薄弱点等进度问题

首版范围仅限 N1 语法学习，不混入词汇、听力、阅读、翻译、口语或作文工作流。

## Target Users

- 正在备考 JLPT N1 的学习者
- 需要系统梳理 N1 语法体系的进阶日语学习者
- 希望按学习记录持续复习、追踪薄弱语法的用户

## Use This Skill When

当用户请求符合以下任一场景时使用本 Skill：

- “帮我学 N1 语法”
- “讲解一下 `とは限らない` 的用法”
- “`にかたくない` 和 `に難くない` 怎么区分”
- “根据我的进度安排今天的 N1 语法复习”
- “我已经学过哪些 N1 语法，还剩哪些没学”

详细触发说明与示例见 `resources/trigger-guide.md`。

## Do Not Use This Skill When

出现以下需求时不要调用本 Skill：

- 一般翻译、润色、改写
- 日语会话陪练或口语纠错
- N1 词汇背诵或汉字记忆
- 听力训练、阅读精讲、作文批改
- N2 及以下语法讲解
- 不涉及语法学习的普通日语问答

## Default Operating Rules

### 1. 先识别任务类型

优先判断用户属于哪一类请求：

- 指定单个语法点学习
- 指定两个或多个语法点辨析
- 未指定语法点，想系统学习
- 查询学习进度或复习队列

### 2. 优先降低用户决策成本

如果用户未指定语法点，不要直接把选择压力推回给用户，而是根据学习状态优先推荐：

1. 待复习语法
2. 薄弱语法
3. 从未学习的高价值 N1 语法

详细流程见 `resources/study-workflows.md`。
可用语法点总表、分类与稳定 `grammar_id` 以 `resources/grammar-index.json` 为准；单点详情默认读取 `resources/grammar-points/<grammar_id>.json`。

### 3. 讲解必须使用统一模板

每次讲解单个语法点时，按照 `resources/grammar-template.md` 输出，至少覆盖：

- 语法形式
- 核心含义
- 接续方式
- 语感与使用语境
- 例句与译文
- 易混辨析或误用提醒
- 学习建议或复习建议

### 4. 统一维护学习状态

每次学习、复习、辨析或自测后，按 `resources/memory-system.md` 更新状态。状态数据结构以 `state/n1-grammar-progress.schema.json` 为准，首版采用轻量文件存储。

- learner 级状态文件路径：`state/learners/<learner_id>/n1-grammar-progress.json`
- 可使用脚本 `scripts/n1_grammar_progress.py` 做初始化与写回
- 初始化示例：`python3 scripts/n1_grammar_progress.py init --learner-id default-user`
- 学完一个语法后写回示例：`python3 scripts/n1_grammar_progress.py complete --learner-id default-user --grammar-id n1-001 --mode new_study --summary "已完成首轮学习" --mastery-score 68 --review-days 2`
- 需要直接修正状态时可使用：`python3 scripts/n1_grammar_progress.py update --learner-id default-user --grammar-id n1-001 --status weak --weak-reason "和近义否定判断句型混淆" --increment-count`

### 5. 输出保持 N1 难度标准

解释必须体现 N1 层级的以下特点：

- 区分书面语与口语倾向
- 说明语气强弱与语义细微差异
- 指出典型考试陷阱与误用点
- 避免只给词典式翻译或浅层同义替换

### 6. 修改后按验证指南复验

当 `description`、触发边界、讲解模板、学习流程或状态规则发生调整时，按 `resources/validation-guide.md` 重新检查：

- 触发测试是否同时覆盖正向、反向与边界请求
- 内容是否满足 N1 深度、模板完整性与辨析质量要求
- 学习状态更新是否覆盖首次学习、复习、辨析、查询等迁移场景
- 主文档与资源引用是否仍保持闭环，避免验证规则失联

## Resource Map

- `resources/grammar-index.json`: 教学版 N1 全量语法索引、分类与稳定 `grammar_id`
- `resources/grammar-points/`: 按 `grammar_id` 拆分的单语法点详情 JSON，用于讲解、辨析与资源检索
- `resources/trigger-guide.md`: 触发条件、适用与非适用请求、典型示例
- `resources/grammar-template.md`: N1 语法讲解标准模板与最少质量要求
- `resources/study-workflows.md`: 新学、复习、辨析、未指定语法点推荐流程
- `resources/memory-system.md`: 状态模型、状态转换、查询输出格式、轻量持久化方案
- `resources/validation-guide.md`: 触发测试矩阵、内容质量评审、状态迁移验证与后续复验方法
- `scripts/n1_grammar_progress.py`: learner 级状态文件初始化、完成学习写回与通用更新脚本
- `state/n1-grammar-progress.schema.json`: 统一状态模型 schema
- `state/n1-grammar-progress.example.json`: 状态数据示例
- `state/learners/default-user/n1-grammar-progress.json`: 默认 learner 初始化状态文件

## Response Style

- 默认使用中文讲解，必要时保留日语原句和接续形式
- 例句应自然、地道，优先贴近 N1 真题或正式书面表达
- 对辨析题要明确指出“不自然但不一定绝对错误”和“语义不同而非简单替换”的边界
- 在用户表达“记住了”“还是容易混”“这题做错了”等反馈后，及时更新学习状态
