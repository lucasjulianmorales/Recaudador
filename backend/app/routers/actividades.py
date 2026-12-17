from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/actividades", tags=["Actividades Extra"])


@router.get("")
def listar_actividades(db: Session = Depends(get_db)):
    actividades = db.query(models.ActividadExtra).order_by(models.ActividadExtra.fecha.desc()).all()
    salida = []
    for act in actividades:
        ingresos = sum(p.monto for p in act.pagos if p.direccion == "ingreso")
        egresos = sum(p.monto for p in act.pagos if p.direccion == "egreso")
        salida.append(
            {
                "id": act.id,
                "titulo": act.titulo,
                "fecha": act.fecha,
                "descripcion": act.descripcion,
                "cantidad_convocados": len(act.participantes),
                "total_ingresos": ingresos,
                "total_egresos_gastos": egresos,
                "balance_neto": ingresos - egresos,
            }
        )
    return salida


@router.post("", status_code=201)
def crear_actividad(payload: schemas.ActividadExtraCreate, db: Session = Depends(get_db)):
    actividad = models.ActividadExtra(
        titulo=payload.titulo,
        fecha=payload.fecha,
        descripcion=payload.descripcion,
    )
    db.add(actividad)
    db.flush()

    for p in payload.participantes:
        miembro = db.query(models.Miembro).filter(models.Miembro.id == p["miembro_id"]).first()
        if not miembro:
            raise HTTPException(status_code=404, detail=f"Miembro {p['miembro_id']} no encontrado")
        db.add(
            models.ActividadParticipante(
                actividad_id=actividad.id,
                miembro_id=p["miembro_id"],
                aporte_acordado=p.get("aporte_acordado", 0.0),
            )
        )

    db.commit()
    db.refresh(actividad)
    return {"id": actividad.id, "titulo": actividad.titulo, "convocados": len(payload.participantes)}
