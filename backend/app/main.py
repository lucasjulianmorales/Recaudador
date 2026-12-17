from fastapi import FastAPI
from fastapi.responses import FileResponse
from pathlib import Path
from .database import Base, engine
from .routers import actividades, asistencia, grupos, miembros, pagos

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Control de Clases, Asistencia y Pagos (MVP Local)",
    version="0.1.0",
)

app.include_router(miembros.router)
app.include_router(grupos.router)
app.include_router(asistencia.router)
app.include_router(actividades.router)
app.include_router(pagos.router)

WEB_DIR = Path(__file__).resolve().parent.parent / "web"


@app.get("/", include_in_schema=False)
def inicio():
    return FileResponse(WEB_DIR / "index.html")


@app.get("/health")
def health():
    return {"status": "ok"}
