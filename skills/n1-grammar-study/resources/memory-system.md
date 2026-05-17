# N1 Grammar Memory System

## Goal

首版记忆系统采用轻量文件存储，用统一状态模型记录用户对每个 N1 语法点的学习进展、复习计划和混淆信息，支持持续学习与进度查询。

## Storage Strategy

- 首版使用结构化文件存储，不引入数据库
- 建议以 JSON 作为主存储格式，便于审计、排序、迁移与后续脚本处理
- 统一字段定义以 `state/n1-grammar-progress.schema.json` 为准

## Status Model

统一使用以下 5 个状态：

- `unseen`: 从未学习或尚未建档
- `learning`: 已开始学习，但仍处于首次吸收阶段
- `review_due`: 已学过，进入待复习状态
- `mastered`: 已较稳定掌握，可低频复习
- `weak`: 易错或反复混淆，需要优先强化

## Recommended Transition Rules

### 初次学习

- 无记录 -> `unseen`
- 开始讲解后 -> `learning`
- 完成首次理解确认后 -> `review_due`

### 复习后

- 复习表现稳定 -> `mastered`
- 复习后仍不稳 -> `review_due`
- 再次出错或混淆严重 -> `weak`

### 薄弱强化后

- 纠正后明显改善 -> `review_due`
- 连续稳定正确 -> `mastered`

## Stable Fields

每个语法点记录至少包含以下字段：

- `grammar_id`: 稳定 ID，例如 `n1-001`
- `grammar`: 语法显示名，例如 `とは限らない`
- `status`: 当前状态
- `first_studied_at`: 首次学习时间
- `last_studied_at`: 最近学习时间
- `review_due_at`: 下次复习时间
- `study_count`: 学习或复习次数
- `mastery_score`: 0 到 100 的掌握度参考值
- `confusions`: 易混语法列表
- `last_mode`: 最近一次学习模式，如 `new_study`、`review`、`distinction`
- `last_summary`: 最近一次学习结论
- `weak_reason`: 当前薄弱原因
- `next_action`: 建议的下一步动作
- `tags`: 可选标签，如 `written`, `formal`, `negative`

## Query Output Formats

### 查询已学

返回 `learning`、`review_due`、`mastered`、`weak` 的聚合结果，建议格式：

```md
## 已学总览
- 学习中：3 个
- 待复习：5 个
- 已掌握：8 个
- 薄弱：2 个
```

### 查询未学

返回 `unseen` 列表，并可附带推荐优先级或原因。

### 查询待复习

按 `review_due_at` 升序列出，并给出“最该先复习的 3 个”。

### 查询薄弱点

优先展示：

- 最近错误次数高
- 重复混淆多
- 已过复习时间仍未巩固

## Top-Level File Structure

建议状态文件顶层包含：

- `version`
- `learner_id`
- `updated_at`
- `summary`
- `grammar_progress`

其中 `summary` 可存放总数统计，`grammar_progress` 存放每个语法点的明细记录。

## Lightweight Persistence Rule

- 首版只要求文件可读、可改、可迁移
- 不强依赖自动调度器
- 即使未来迁移到数据库，也应保留当前字段语义不变
