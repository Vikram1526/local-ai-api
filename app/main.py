import requests
from fastapi import Depends, FastAPI, HTTPException, Response, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from . import ai, models, schemas
from .database import Base, engine, get_db

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Local AI-Powered CRUD API")


@app.get("/")
def serve_ui():
    return FileResponse("static/index.html")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/notes", response_model=schemas.NoteOut, status_code=status.HTTP_201_CREATED)
def create_note(data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = models.Note(title=data.title, content=data.content)
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@app.get("/notes", response_model=list[schemas.NoteOut])
def get_all_notes(db: Session = Depends(get_db)):
    return db.query(models.Note).all()


@app.get("/notes/{note_id}", response_model=schemas.NoteOut)
def get_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    return note


@app.put("/notes/{note_id}", response_model=schemas.NoteOut)
def update_note(note_id: int, data: schemas.NoteIn, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    note.title = data.title
    note.content = data.content
    db.commit()
    db.refresh(note)
    return note


@app.delete("/notes/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_note(note_id: int, db: Session = Depends(get_db)):
    note = db.get(models.Note, note_id)
    if not note:
        raise HTTPException(status_code=404, detail="Note not found")
    db.delete(note)
    db.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.post("/ai/ask", response_model=schemas.QAHistoryOut, status_code=status.HTTP_201_CREATED)
def ask_ai(data: schemas.Question, db: Session = Depends(get_db)):
    try:
        answer = ai.ask_model(data.question)
    except requests.exceptions.RequestException as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Ollama service is unavailable: {exc}",
        ) from exc

    record = models.QAHistory(question=data.question, answer=answer)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


@app.get("/ai/history", response_model=list[schemas.QAHistoryOut])
def get_ai_history(db: Session = Depends(get_db)):
    return db.query(models.QAHistory).order_by(models.QAHistory.id.desc()).all()
