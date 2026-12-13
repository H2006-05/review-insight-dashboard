# 评论洞察台

面向课程演示的中文评论分析系统，包含关键词提取、情感分类、批量分析和模板化报告生成。

## 技术栈

- 前端：Vue 3、Vite、Element Plus、Axios
- 后端：FastAPI、SQLAlchemy、jieba、scikit-learn
- 数据库：开发默认 SQLite；答辩建议配置 MySQL，并用 Navicat 检查和维护数据

## 本机启动

先准备 Python 3.10+、Node.js 20+。终端一：

    cd backend
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    uvicorn app.main:app --reload

终端二：

    cd frontend
    npm install
    npm run dev

打开 http://localhost:5173。API 文档位于 http://localhost:8000/docs。初次情感分析会自动训练分类器；若没有下载 ChnSentiCorp，系统用小型内置演示语料，正式测试前请下载课程数据并重新训练。

## 使用 MySQL 与 Navicat

在 Navicat 创建 utf8mb4 数据库 review_nlp，然后执行 sql/schema.sql。复制 backend/.env.example 为 backend/.env，填写 MySQL 用户名、密码和主机。SQLAlchemy 会在服务启动时建表，schema.sql 同时供 Navicat 检查结构。不要把真实密码提交到版本库。

## 功能与数据流

1. 关键词提取：jieba 分词和 TF-IDF 排序，单独页面提交文本并展示词项与权重。
2. 情感分类：字符级 TF-IDF 特征 + Logistic Regression，返回正向/负向类别和置信度；置信度低于阈值时展示为中性。
3. 批量分析与报告：保存任务、评论和分析结果；报告根据实际分类统计及高频关键词生成，不依赖外部大模型 API。

批量分析会把原文、情感结果和关键词写入数据库。报告生成为可追溯的模板化文本。该模型是课程演示基线，不应被当成生产级评论审核工具。

## 语料

正式训练语料为 ChnSentiCorp_htl_all，来源为 SophonPlus/ChineseNlpCorpus。下载文件有 7766 行，其中清洗后 7765 条有效评论：正向 5322 条、负向 2443 条。数据文件不随代码提交；在 backend 目录运行：

    python -m scripts.download_dataset
    python -m scripts.train_sentiment

训练脚本打印准确率、精确率、召回率和 F1。API 在进程内缓存训练好的模型；更换语料后需重启后端。来源、使用边界和实验记录模板见 docs/report-outline.md；当前运行记录见 docs/test-results.md。数据页面未明确说明再分发许可，请仅按数据源允许的范围用于课程实验，公开分享数据前先核实授权。

## 小组成员与分工

- 邢元旭（2024900451）：负责关键词提取功能。
- 黄俊豪（2024900430）：负责评论情感分类功能。
- 叶青松（2024900454）：负责分析报告生成功能。

每名成员独立负责所属功能的设计、实现、测试、报告撰写和代码讲解；系统集成由三人共同完成。详细分工见 docs/project-plan.md。
