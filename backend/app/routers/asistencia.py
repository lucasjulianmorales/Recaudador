from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/grupos/{grupo_id}/asistencia", tags=["Asistencia"])


@router.post("", status_code=201)
def registrar_asistencia(
    grupo_id: int, payload: schemas.SesionAsistenciaCreate, db: Session = Depends(get_db)
):
    grupo = db.query(models.Grupo).filter(models.Grupo.id == grupo_id).first()
    if not grupo:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")

    sesion = (
        db.query(models.SesionClase)
        .filter(models.SesionClase.grupo_id == grupo_id, models.SesionClase.fecha == payload.fecha)
        .first()
    )
    if not sesion:
        sesion = models.SesionClase(grupo_id=grupo_id, fecha=payload.fecha, tema=payload.tema)
        db.add(sesion)
        db.flush()
    elif payload.tema is not None:
        sesion.tema = payload.tema

    for item in payload.registros:
        miembro_id = item["miembro_id"]
        estado = item.get("estado", "presente")
        asist = (
            db.query(models.Asistencia)
            .filter(models.Asistencia.sesion_id == sesion.id, models.Asistencia.miembro_id == miembro_id)
            .first()
        )
        if asist:
            asist.estado = estado
        else:
            db.add(models.Asistencia(sesion_id=sesion.id, miembro_id=miembro_id, estado=estado))

    db.commit()
    return {"sesion_id": sesion.id, "fecha": str(sesion.fecha), "total_registros": len(payload.registros)}
