# 项目实施方案：评论洞察台

## 项目边界

面向酒店/商品评论的本地分析 Web 应用。核心流程为文本输入、关键词提取、情感分类、批量任务持久化和报告生成。项目包含三项可单独操作、可验证输出的 NLP 功能：关键词提取、情感分类、模板化分析报告生成。用户和权限管理不纳入本期范围。

## 三人分工

小组成员为邢元旭（2024900451）、黄俊豪（2024900430）、叶青松（2024900454）。每位成员独立完成其核心模块的需求设计、实现、正常/异常测试、报告章节和代码讲解；组员互相评审与联调不替代模块责任人。

| 成员 | 核心功能 | 主要代码 | 测试与报告 | 独立讲解要点 |
|---|---|---|---|---|
| 成员 A：邢元旭（2024900451） | 中文关键词提取 | backend/app/nlp/keywords.py、POST /keywords/extract、工作台关键词页 | 正常评论、空文本、停用词文本；说明 jieba 分词、TF-IDF 权重与 Top-K 输出 | 展示原文如何分词，解释权重排序和停用词过滤，逐步讲解 API 输入输出与页面结果 |
| 成员 B：黄俊豪（2024900430） | 评论情感分类 | backend/app/nlp/sentiment.py、POST /sentiment/predict、情感分类页 | 训练/测试划分、Accuracy/Precision/Recall/F1；说明二分类数据如何映射以及低置信度中性阈值 | 解释字符 n-gram TF-IDF、Logistic Regression、概率和阈值；讲清语料来源与误差局限 |
| 成员 C：叶青松（2024900454） | 分析报告生成 | backend/app/api.py 的 reports/generate、批量分析流程和报告预览 | 对照数据库计数核验报告统计、测试空关键词/不同情感占比；说明报告模板字段 | 从批次 ID 追踪评论和结果，演示统计聚合、关键词汇总、报告保存及前端展示 |

## 接口约定

统一前缀 /api/v1，JSON UTF-8。成功响应直接返回各接口定义的 JSON 字段；参数错误由 FastAPI 返回 422，资源不存在返回 404。文本批次最多 100 条、单条最多 2000 字符。主要接口：

| 方法与路径 | 请求 | 用途 |
|---|---|---|
| POST /keywords/extract | {"texts":["评论文本"]} | 返回词语与 TF-IDF 权重 |
| POST /sentiment/predict | {"texts":["评论文本"]} | 返回标签、置信度与测试集指标 |
| POST /analysis/batches | {"title":"任务名","texts":["评论"]} | 批量分析并持久化任务、原文和结果 |
| GET /batches、GET /batches/{id} | 无请求体 | 查询任务列表或任务详情 |
| POST /reports/generate | {"batch_id":1} | 汇总批次结果并保存报告 |
| GET /dashboard | 无请求体 | 返回任务总数、评论情感计数和近期任务 |

## 数据表

| 表 | 主要字段 | 用途 |
|---|---|---|
| analysis_batches | id、title、total_count、各情感计数、created_at | 批量任务与汇总计数 |
| comments | id、batch_id、content、created_at | 原始评论，一批对多条评论 |
| analysis_results | id、comment_id、sentiment_label、sentiment_score、keywords_json | 每条评论一条分析结果 |
| reports | id、batch_id、content、stats_json、created_at | 保存生成报告与统计快照 |

Navicat 管理 MySQL 数据库 review_nlp，建表脚本见 sql/schema.sql。外键保证批次、评论、结果、报告关系；报告及关键词使用 JSON 保存结构化统计。课程演示默认 SQLite 是为无数据库环境提供的启动兜底，正式答辩应在 backend/.env 配置 MySQL。

## 联调节奏与验收

1. 先用接口文档确认字段、标签取值、长度限制和错误状态；前后端各用固定样例独立开发。
2. 每人先完成所属算法函数、API 与页面，再用 pytest/API 文档进行模块验证。
3. 联调批量路径：Vue 输入多条评论 → FastAPI 分类和提词 → MySQL 保存 → 页面展示 → 生成报告 → Navicat 查询对应记录。
4. 验收三项 NLP 功能都有独立操作入口；准备正常、边界和异常输入；记录真实运行截图与评价指标。

## 讲解顺序

先介绍业务场景和数据来源，再演示关键词提取、情感分类、批量任务与报告。每位负责人打开自己负责的核心函数，按输入、处理过程、输出和测试结果讲解，不逐行复述代码。最后展示接口调用、数据库关联记录及整体测试结果。
