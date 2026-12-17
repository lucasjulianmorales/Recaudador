import shutil
from datetime import date
from pathlib import Path
from uuid import uuid4
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import UPLOADS_DIR, get_db

router = APIRouter(prefix="/pagos", tags=["Pagos y Comprobantes"])

TIPOS_PERMITIDOS = {
    "application/pdf": ".pdf",
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
}


@router.get("", response_model=list[schemas.PagoOut])
def listar_pagos(
    direccion: schemas.DireccionPago | None = None,
    actividad_id: int | None = None,
    miembro_id: int | None = None,
    db: Session = Depends(get_db),
):
    q = db.query(models.Pago)
    if direccion:
        q = q.filter(models.Pago.direccion == direccion)
    if actividad_id:
        q = q.filter(models.Pago.actividad_id == actividad_id)
    if miembro_id:
        q = q.filter(models.Pago.miembro_id == miembro_id)
    return q.order_by(models.Pago.fecha_pago.desc(), models.Pago.id.desc()).all()


@router.post("", response_model=schemas.PagoOut, status_code=201)
def crear_pago_con_comprobante(
    direccion: schemas.DireccionPago = Form(...),
    concepto: str = Form(...),
    monto: float = Form(...),
    fecha_pago: date = Form(default_factory=date.today),
    periodo: str | None = Form(None),
    medio_pago: schemas.MedioPago = Form("transferencia"),
    notas: str | None = Form(None),
    miembro_id: int | None = Form(None),
    grupo_id: int | None = Form(None),
    actividad_id: int | None = Form(None),
    comprobante: UploadFile | None = File(None),
    db: Session = Depends(get_db),
):
    if monto <= 0:
        raise HTTPException(status_code=400, detail="El monto debe ser mayor a 0")

    pago = models.Pago(
        direccion=direccion,
        concepto=concepto,
        monto=monto,
        fecha_pago=fecha_pago,
        periodo=periodo,
        medio_pago=medio_pago,
        notas=notas,
        miembro_id=miembro_id,
        grupo_id=grupo_id,
        actividad_id=actividad_id,
    )
    db.add(pago)
    db.flush()

    if comprobante and comprobante.filename:
        if comprobante.content_type not in TIPOS_PERMITIDOS:
            raise HTTPException(
                status_code=400,
                detail="Formato no soportado. Usa PDF, JPG, PNG o WEBP.",
            )
        ext = TIPOS_PERMITIDOS[comprobante.content_type]
        nombre_disco = f"{uuid4().hex}{ext}"
        ruta_destino = UPLOADS_DIR / nombre_disco

        with ruta_destino.open("wb") as buffer:
            shutil.copyfileobj(comprobante.file, buffer)

        tamano = ruta_destino.stat().st_size
        db.add(
            models.Comprobante(
                pago_id=pago.id,
                nombre_original=Path(comprobante.filename).name,
                nombre_archivo=nombre_disco,
                mime_type=comprobante.content_type,
                tamano_bytes=tamano,
            )
        )

    db.commit()
    db.refresh(pago)
    return pago


@router.get("/comprobantes/{comprobante_id}/archivo")
def obtener_comprobante(comprobante_id: int, db: Session = Depends(get_db)):
    comp = db.query(models.Comprobante).filter(models.Comprobante.id == comprobante_id).first()
    if not comp:
        raise HTTPException(status_code=404, detail="Comprobante no encontrado")

    ruta = UPLOADS_DIR / comp.nombre_archivo
    if not ruta.exists():
        raise HTTPException(status_code=404, detail="Archivo no encontrado en /uploads")

    return FileResponse(
        path=ruta,
        media_type=comp.mime_type,
        filename=comp.nombre_original,
    )
