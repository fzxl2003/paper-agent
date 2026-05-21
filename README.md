# Paper Agent

基于 **FastAPI + Streamlit + SQLite + MinerU + Chroma + OpenAI兼容API** 的文献阅读工作流。

## 已实现能力
- PDF 上传后自动解析为 Markdown（优先 MinerU，失败回退 pypdf）。
- 元数据管理（标题/作者/年份/备注/标签）。
- 自动标签（基于全文与提示词）。
- 单文档报告（调用 OpenAI 兼容 Chat Completions）。
- 多文档横向总结（调用 OpenAI 兼容 Chat Completions）。
- 向量索引（Chroma Persistent）按 `paper_id` 分块存储。

## 统一配置
系统统一使用 `app/core/config.py` 读取配置，并支持 `.env` 覆盖（参考 `.env.example`）。

## 本地运行
```bash
cp .env.example .env
pip install -r requirements.txt
bash run.sh
```

## Docker 单容器部署
```bash
docker compose up --build -d
```
