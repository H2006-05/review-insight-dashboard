# 本机测试记录

测试日期：2026-12-12。测试语料：backend/data/ChnSentiCorp_htl_all.csv，下载后有效样本 7765 条（正向 5322，负向 2443）。

## 自动测试

| 项目 | 结果 |
|---|---|
| FastAPI pytest | 正式语料配置 8 passed；缺失语料、回退内置演示集配置 8 passed |
| 覆盖范围 | 关键词正常/空输入、情感正常输出/空输入/指标、空任务名、批次分析与报告生成、查询和报告的缺失批次 404 |
| 前端生产构建 | 通过，Vite 6.4.6；Element Plus 聚合包触发超过 500 KB 的 chunk 提示，不影响构建 |

## NLP 评估

使用字符级 1-2 gram TF-IDF 与 Logistic Regression；固定 random_state=42，采用分层 80/20 train/test 划分。以下为本机训练脚本的测试集指标，不代表生产环境或跨领域表现。

| 指标 | 得分 |
|---|---:|
| Accuracy | 0.8860 |
| Precision | 0.9395 |
| Recall | 0.8910 |
| F1 | 0.9146 |

该指标针对语料的二分类标签。界面把低于 0.55 置信度的预测显示为“中性”，中性阈值不是独立训练类别，也未参与上述二分类指标计算。

## 接口与页面冒烟检查

| 检查 | 结果 |
|---|---|
| Vue 开发页 | HTTP 200 |
| GET /api/v1/health | 返回 status=ok |
| POST /api/v1/sentiment/predict | 正向、负向样例分别返回 positive、negative；同时返回四项评估指标 |
| POST /api/v1/keywords/extract | 返回关键词及权重 |
| MySQL 服务端口 | 本机 127.0.0.1:3306 可连接；本次未用用户凭据验证数据库登录或建表 |

正式答辩前应在 Navicat 用小组自己的账号执行 sql/schema.sql，配置 backend/.env 后，重新进行一次批次保存、结果查询和报告生成的 MySQL 端到端测试，并用实际截图替换报告中的待补项。
