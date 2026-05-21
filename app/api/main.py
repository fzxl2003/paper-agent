from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form, Depends, HTTPException
from sqlmodel import Session, select

from app.core.config import settings
from app.db.models import Paper
from app.db.session import get_session, init_db
from app.schemas.paper import CompareRequest
from app.services.llm import build_single_paper_report, compare_papers
from app.services.parser import parse_pdf_to_markdown
from app.services.tagging import auto_tag
from app.services.vector_store import index_paper_content

app = FastAPI(title=settings.app_name)


@app.on_event("startup")
def on_startup() -> None:
    settings.library_dir.mkdir(parents=True, exist_ok=True)
    settings.config_chat_dir.mkdir(parents=True, exist_ok=True)
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/papers/upload")
async def upload_paper(
    file: UploadFile = File(...),
    title: str = Form(""),
    authors: str = Form(""),
    year: int | None = Form(None),
    custom_note: str = Form(""),
    user_tags: str = Form(""),
    session: Session = Depends(get_session),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    pdf_path = settings.library_dir / file.filename
    content = await file.read()
    pdf_path.write_bytes(content)

    md = parse_pdf_to_markdown(pdf_path)
    tags = auto_tag(md, custom_note)

    paper = Paper(
        title=title or Path(file.filename).stem,
        authors=authors,
        year=year,
        source_pdf=str(pdf_path),
        parsed_markdown=md,
        custom_note=custom_note,
        auto_tags=tags,
        user_tags=user_tags,
        status="parsed",
    )
    session.add(paper)
    session.commit()
    session.refresh(paper)
    chunk_count = 0
    if paper.id is not None:
        chunk_count = index_paper_content(paper.id, md)
    return {"id": paper.id, "status": paper.status, "auto_tags": paper.auto_tags, "chunk_count": chunk_count}


@app.get("/papers")
def list_papers(session: Session = Depends(get_session)):
    return session.exec(select(Paper).order_by(Paper.created_at.desc())).all()


@app.get("/papers/{paper_id}")
def get_paper(paper_id: int, session: Session = Depends(get_session)):
    paper = session.get(Paper, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return paper


@app.post("/papers/{paper_id}/report")
def single_paper_report(paper_id: int, session: Session = Depends(get_session)):
    paper = session.get(Paper, paper_id)
    if not paper:
        raise HTTPException(status_code=404, detail="Paper not found")
    return build_single_paper_report(paper.parsed_markdown)


@app.post("/papers/compare")
def compare(req: CompareRequest, session: Session = Depends(get_session)):
    papers = [session.get(Paper, pid) for pid in req.paper_ids]
    valid = [p for p in papers if p]
    if len(valid) < 2:
        raise HTTPException(status_code=400, detail="At least two valid papers are required")
    summary = compare_papers([p.parsed_markdown for p in valid], req.prompt)
    return {"summary": summary, "paper_count": len(valid)}
