# N1 Grammar Study Skill

一个面向 `JLPT N1` 语法学习的专用 Skill 项目，目标是把 `N1 语法讲解`、`近义辨析`、`学习推荐` 和 `学习进度跟踪` 放进同一套可维护、可扩展的资源体系里。

本仓库不是单纯的一段提示词，而是一套完整的 Skill 资产，包括：

- `Skill.md` 主入口
- `N1 语法全量索引`
- `152` 个独立语法点详情文件
- 学习流程与讲解模板
- learner 级进度状态模型
- 进度初始化与写回脚本

## 项目目标

这个 Skill 主要解决 3 类问题：

1. 帮用户系统学习和理解 `N1 语法点`
2. 提供适合 `JLPT N1` 的专业讲解内容，而不是浅层翻译
3. 记录用户当前学了什么、没学什么、哪些待复习、哪些是薄弱点

## 核心能力

### 1. 单个语法点讲解

支持按统一模板讲解任意一个 N1 语法点，至少覆盖：

- 语法形式
- 核心含义
- 接续方式
- 语感与使用语境
- 例句与译文
- 易混辨析
- 常见误用
- 记忆抓手
- 学习建议

### 2. 近义语法辨析

适合处理这类请求：

- `にかたくない` 和 `に難くない` 怎么区分
- `とは限らない` 和 `とは言えない` 有什么差别
- `ものを` 和 `のに` 在责备语气上有什么不同

### 3. 未指定语法点时自动推荐

当用户只说“我想学 N1 语法”时，Skill 会优先按下面顺序推荐：

1. `待复习`
2. `薄弱`
3. `未学但高价值`
4. `正在学习中`

### 4. 学习进度跟踪

Skill 支持 learner 级状态文件，记录：

- 哪些语法点 `unseen`
- 哪些语法点 `learning`
- 哪些语法点 `review_due`
- 哪些语法点 `mastered`
- 哪些语法点 `weak`

## 资源规模

当前仓库已包含：

- `1` 份 N1 全量语法索引：`resources/grammar-index.json`
- `152` 个语法点详情文件：`resources/grammar-points/n1-001.json` 到 `n1-152.json`
- `1` 套统一讲解模板：`resources/grammar-template.md`
- `1` 套学习流程：`resources/study-workflows.md`
- `1` 套记忆系统说明：`resources/memory-system.md`
- `1` 套验证规则：`resources/validation-guide.md`

说明：

- 本项目中的“全量”指教学版、备考版的 N1 语法资源池
- 它基于主流教材和常见备考资料的并集整理
- 它不是 JLPT 官方发布的唯一固定语法清单

## 仓库结构

```text
.
├── images/
├── scripts/
│   └── n1_grammar_progress.py
├── skills/
│   └── n1-grammar-study/
│       ├── Skill.md
│       └── resources/
│           ├── grammar-index.json
│           ├── grammar-points/
│           ├── grammar-template.md
│           ├── memory-system.md
│           ├── study-workflows.md
│           ├── trigger-guide.md
│           └── validation-guide.md
└── state/
    ├── learners/
    │   └── default-user/
    │       └── n1-grammar-progress.json
    ├── n1-grammar-progress.example.json
    └── n1-grammar-progress.schema.json
```

## Skill 主入口

Skill 主文件位于：

- [Skill.md](skills/n1-grammar-study/Skill.md)

它定义了：

- 何时触发这个 Skill
- 何时不要触发
- 默认工作流程
- 资源映射
- 学习状态更新规则

适合触发的请求包括：

- “帮我学 N1 语法”
- “讲解一下 `とは限らない`”
- “`にかたくない` 和 `に難くない` 怎么区分”
- “根据我的记录安排今天的 N1 语法复习”
- “我已经学过哪些 N1 语法，还剩哪些没学”

## 语法资源设计

### 索引层

`grammar-index.json` 负责提供：

- 稳定的 `grammar_id`
- 分类信息
- 优先级
- 全局语法点清单

### 详情层

`grammar-points/*.json` 负责提供每个语法点的详细信息。

例如：

- [n1-001.json](skills/n1-grammar-study/resources/grammar-points/n1-001.json)
- [n1-152.json](skills/n1-grammar-study/resources/grammar-points/n1-152.json)

每个语法点详情文件至少包含这些字段：

- `grammar_id`
- `grammar`
- `category`
- `priority`
- `meaning`
- `structure`
- `register`
- `usage_notes`
- `examples`
- `confusions`
- `common_mistakes`
- `memory_hook`
- `tags`

这样设计的好处是：

- 便于按 `grammar_id` 检索
- 便于和学习进度关联
- 便于后续扩展题库、辨析、复习推荐

## 学习进度系统

### 状态文件

默认用户的状态文件在：

- [default-user/n1-grammar-progress.json](state/learners/default-user/n1-grammar-progress.json)

状态 schema 在：

- [n1-grammar-progress.schema.json](state/n1-grammar-progress.schema.json)

### 支持的状态

- `unseen`
- `learning`
- `review_due`
- `mastered`
- `weak`

### 记录字段

每条 learner 记录至少包含：

- `grammar_id`
- `grammar`
- `status`
- `first_studied_at`
- `last_studied_at`
- `review_due_at`
- `study_count`
- `mastery_score`
- `confusions`
- `last_mode`
- `last_summary`
- `weak_reason`
- `next_action`
- `tags`

## 进度写回脚本

进度脚本位于：

- [n1_grammar_progress.py](scripts/n1_grammar_progress.py)

它提供 3 个核心命令：

- `init`
- `complete`
- `update`

### 初始化 learner 状态

```bash
python3 scripts/n1_grammar_progress.py init --learner-id default-user
```

### 学完一个语法点后写回

```bash
python3 scripts/n1_grammar_progress.py complete \
  --learner-id default-user \
  --grammar-id n1-001 \
  --mode new_study \
  --summary "已完成首轮学习" \
  --mastery-score 68 \
  --review-days 2
```

### 手动更新状态

```bash
python3 scripts/n1_grammar_progress.py update \
  --learner-id default-user \
  --grammar-id n1-001 \
  --status weak \
  --weak-reason "和近义否定判断句型混淆" \
  --increment-count
```

## 使用方式

### 作为 Skill 资源仓库使用

如果你正在构建 Claude / Claude Code / Trae 风格的自定义 Skill，这个仓库可以直接作为 N1 语法学习模块的资源基础：

- `Skill.md` 提供 Skill 入口说明
- `resources/` 提供教学内容与流程规则
- `state/` 提供学习状态模型
- `scripts/` 提供轻量写回能力

### 作为教学资源库使用

你也可以把它当作一个结构化的 N1 语法知识库：

- 按索引浏览所有语法点
- 按 `grammar_id` 查详情
- 按分类做系统学习
- 按状态做复习推荐

## 项目构建过程截图

下面这些截图记录了这个 Skill 从资料收集到方案设计、资源生成和状态系统落地的过程。

### 1. 从飞书资料夹收集 N1 语法信息

![先收集语法信息](images/1-先收集语法信息.png)

### 2. 先生成 N1 完整语法池

![生成完整N1语法列表](images/2-生成完整N1语法列表.png)

### 3. 用 Spec 驱动方式先做方案设计

![先生成计划和SPEC文档](images/3-先用SPEC再结合技能生成要求-先生成计划和SPEC文档.png)

### 4. 方案文档细化到 Skill 结构、资源与记忆系统

![生成方案文档详情](images/4-生成方案文档详情.png)

### 5. 生成全量详情资源与进度状态文件

![生成结果](images/5-生成.png)

## 设计原则

这个项目遵循了几条关键原则：

- `聚焦`：只做 N1 语法学习，不混入词汇、听力、阅读、翻译、作文等工作流
- `结构化`：索引、详情、模板、流程、状态分层清晰
- `可扩展`：后续可以继续补题库、辨析集、复习策略和查询能力
- `可验证`：有单独的验证指南，不把所有规则都塞进一个文件
- `轻量持久化`：先用 JSON 文件把学习进度跑通，不急着上数据库

## 后续可以继续做什么

下一步可继续扩展：

- 自动按 `grammar_id` 读取详情并直接输出完整讲解
- 增加 `list-due`、`list-weak`、`recommend-next` 查询脚本
- 为每个语法点补更多高质量例句和更精细的近义辨析
- 把 `confusions` 做成双向链接图
- 增加 learner 多用户管理与统计视图

## 免责声明

- 本仓库中的 N1 语法索引属于教学用途整理
- 不宣称与 JLPT 官方存在一一对应的唯一固定语法清单
- 语法点边界、拆分方式、变体并列方式可能与不同教材存在差异

## License

如果你准备公开发布，建议补充一个明确的开源许可证，例如 `MIT` 或 `Apache-2.0`。
