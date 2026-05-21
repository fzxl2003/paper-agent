def auto_tag(content: str, hint: str = "") -> str:
    tags = []
    text = f"{hint} {content}".lower()
    if "dataset" in text:
        tags.append("dataset")
    if "baseline" in text:
        tags.append("baseline")
    if "llm" in text or "language model" in text:
        tags.append("llm")
    return ",".join(tags) or "unclassified"
