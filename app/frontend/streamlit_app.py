import requests
import streamlit as st

from app.core.config import settings

API = settings.api_base_url

st.set_page_config(page_title=settings.app_name, layout="wide")
st.title("Paper Agent 文献工作台")

with st.sidebar:
    st.header("上传 PDF")
    pdf = st.file_uploader("选择 PDF 文件", type=["pdf"])
    title = st.text_input("标题(可选)")
    authors = st.text_input("作者(可选)")
    year = st.number_input("年份(可选)", min_value=1900, max_value=2100, value=2024)
    note = st.text_area("自定义备注/提示词")
    user_tags = st.text_input("用户标签")
    if st.button("上传并解析", type="primary") and pdf:
        files = {"file": (pdf.name, pdf.getvalue(), "application/pdf")}
        data = {
            "title": title,
            "authors": authors,
            "year": int(year),
            "custom_note": note,
            "user_tags": user_tags,
        }
        r = requests.post(f"{API}/papers/upload", files=files, data=data, timeout=120)
        st.write(r.json())

st.subheader("文献看板")
r = requests.get(f"{API}/papers", timeout=30)
papers = r.json() if r.ok else []
selected = []
for p in papers:
    checked = st.checkbox(f"[{p['id']}] {p['title']} ({p.get('year')}) | 标签: {p.get('auto_tags','')}/{p.get('user_tags','')}")
    if checked:
        selected.append(p["id"])

prompt = st.text_area("对比提示", value="请重点比较 datasets/metrics/baselines/results")
if st.button("生成横向对比") and len(selected) >= 2:
    rsp = requests.post(f"{API}/papers/compare", json={"paper_ids": selected, "prompt": prompt}, timeout=120)
    st.markdown(rsp.json().get("summary", ""))
