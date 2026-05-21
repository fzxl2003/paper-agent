from __future__ import annotations

from pathlib import Path
from pypdf import PdfReader


def _fallback_parse_pdf(pdf_path: Path) -> str:
    reader = PdfReader(str(pdf_path))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        pages.append(f"## Page {i}\n\n{text}")
    return "\n\n".join(pages)


def parse_pdf_to_markdown(pdf_path: Path) -> str:
    """Try MinerU first; fallback to pypdf extraction as markdown text."""
    try:
        # MinerU SDKs differ by version; this branch is a best-effort adapter.
        from magic_pdf.data.data_reader_writer import FileBasedDataWriter  # type: ignore
        from magic_pdf.model.doc_analyze_by_custom_model import doc_analyze  # type: ignore

        output_dir = pdf_path.parent / f"{pdf_path.stem}_mineru"
        output_dir.mkdir(parents=True, exist_ok=True)

        with pdf_path.open("rb") as f:
            pdf_bytes = f.read()

        result = doc_analyze(pdf_bytes, ocr=False)
        md_writer = FileBasedDataWriter(str(output_dir))
        markdown = result.get_markdown(md_writer)
        if markdown and markdown.strip():
            return markdown
    except Exception:
        pass

    return _fallback_parse_pdf(pdf_path)
