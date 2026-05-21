from __future__ import annotations

from typing import Iterable
from openai import OpenAI
from app.core.config import settings


def _client() -> OpenAI:
    return OpenAI(api_key=settings.llm_api_key or "EMPTY", base_url=settings.llm_base_url, timeout=settings.llm_timeout)


def _chat(prompt: str) -> str:
    client = _client()
    resp = client.chat.completions.create(
        model=settings.llm_model,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
    )
    return resp.choices[0].message.content or ""


def build_single_paper_report(content: str) -> dict:
    prompt = (
        "请根据以下论文文本输出JSON，字段包括: "
        "research_background, innovations, limitations, method。"
        "内容应简洁专业。论文内容:\n\n" + content[:18000]
    )
    text = _chat(prompt)
    return {"raw": text}


def compare_papers(contents: Iterable[str], prompt: str) -> str:
    merged = "\n\n---\n\n".join(contents)
    full_prompt = (
        f"{prompt}\n"
        "请重点结构化比较Datasets, Metrics, Baselines, Results, 局限性。\n"
        "论文内容如下:\n\n" + merged[:30000]
    )
    return _chat(full_prompt)
