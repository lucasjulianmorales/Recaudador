from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/miembros", tags=["Miembros"])


@router.get("", response_model=list[schemas.MiembroOut])
def listar_miembros(
    q: str | None = Query(None, description="Buscar por nombre, apellido o teléfono"),
    solo_activos: bool = False,
    db: Session = Depends(get_db),
):
    query = db.query(models.Miembro)
    if solo_activos:
        query = query.filter(models.Miembro.activo.is_(True))
    if q:
        patron = f"%{q.strip()}%"
        query = query.filter(
            models.Miembro.nombre.ilike(patron)
            | models.Miembro.apellido.ilike(patron)
            | models.Miembro.telefono.ilike(patron)
        )
    return query.order_by(models.Miembro.apellido, models.Miembro.nombre).all()


@router.post("", response_model=schemas.MiembroOut, status_code=201)
def crear_miembro(payload: schemas.MiembroCreate, db: Session = Depends(get_db)):
    miembro = models.Miembro(**payload.model_dump())
    db.add(miembro)
    db.commit()
    db.refresh(miembro)
    return miembro


@router.patch("/{miembro_id}", response_model=schemas.MiembroOut)
def actualizar_miembro(
    miembro_id: int, payload: schemas.MiembroUpdate, db: Session = Depends(get_db)
):
    miembro = db.query(models.Miembro).filter(models.Miembro.id == miembro_id).first()
    if not miembro:
        raise HTTPException(status_code=404, detail="Miembro no encontrado")
    for campo, valor in payload.model_dump(exclude_unset=True).items():
        setattr(miembro, campo, valor)
    db.commit()
    db.refresh(miembro)
    return miembro


@router.delete("/{miembro_id}", status_code=204)
def eliminar_miembro(miembro_id: int, db: Session = Depends(get_db)):
    miembro = db.query(models.Miembro).filter(models.Miembro.id == miembro_id).first()
    if not miembro:
        raise HTTPException(status_code=404, detail="Miembro no encontrado")
    db.delete(miembro)
    db.commit()
