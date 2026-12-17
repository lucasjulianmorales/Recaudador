from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas
from ..database import get_db

router = APIRouter(prefix="/grupos", tags=["Grupos"])


@router.get("", response_model=list[schemas.GrupoOut])
def listar_grupos(db: Session = Depends(get_db)):
    return db.query(models.Grupo).order_by(models.Grupo.nombre).all()


@router.get("/{grupo_id}/miembros")
def listar_miembros_grupo(grupo_id: int, db: Session = Depends(get_db)):
    grupo = db.query(models.Grupo).filter(models.Grupo.id == grupo_id).first()
    if not grupo:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")
    vinculos = db.query(models.GrupoMiembro).filter(
        models.GrupoMiembro.grupo_id == grupo_id,
        models.GrupoMiembro.activo.is_(True),
    ).all()
    return [{"miembro_id": v.miembro_id, "nombre": v.miembro.nombre,
             "apellido": v.miembro.apellido, "monto_personalizado": v.monto_personalizado}
            for v in vinculos]


@router.post("", response_model=schemas.GrupoOut, status_code=201)
def crear_grupo(payload: schemas.GrupoCreate, db: Session = Depends(get_db)):
    grupo = models.Grupo(**payload.model_dump())
    db.add(grupo)
    db.commit()
    db.refresh(grupo)
    return grupo


@router.post("/{grupo_id}/miembros", status_code=201)
def asignar_miembro_a_grupo(
    grupo_id: int, payload: schemas.AsignarMiembroGrupo, db: Session = Depends(get_db)
):
    grupo = db.query(models.Grupo).filter(models.Grupo.id == grupo_id).first()
    if not grupo:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")

    miembro = db.query(models.Miembro).filter(models.Miembro.id == payload.miembro_id).first()
    if not miembro:
        raise HTTPException(status_code=404, detail="Miembro no encontrado")

    vinculo = (
        db.query(models.GrupoMiembro)
        .filter(
            models.GrupoMiembro.grupo_id == grupo_id,
            models.GrupoMiembro.miembro_id == payload.miembro_id,
        )
        .first()
    )
    if vinculo:
        vinculo.activo = True
        vinculo.monto_personalizado = payload.monto_personalizado
    else:
        vinculo = models.GrupoMiembro(
            grupo_id=grupo_id,
            miembro_id=payload.miembro_id,
            monto_personalizado=payload.monto_personalizado,
            activo=True,
        )
        db.add(vinculo)

    db.commit()
    return {"detalle": "Miembro asignado al grupo", "grupo_id": grupo_id, "miembro_id": payload.miembro_id}


@router.get("/{grupo_id}/resumen-cobros")
def resumen_cobros_grupo(grupo_id: int, db: Session = Depends(get_db)):
    grupo = db.query(models.Grupo).filter(models.Grupo.id == grupo_id).first()
    if not grupo:
        raise HTTPException(status_code=404, detail="Grupo no encontrado")

    vinculos = (
        db.query(models.GrupoMiembro)
        .filter(models.GrupoMiembro.grupo_id == grupo_id, models.GrupoMiembro.activo.is_(True))
        .all()
    )

    resultado = []
    for v in vinculos:
        tarifa = v.monto_personalizado if v.monto_personalizado is not None else grupo.monto_base
        clases_presentes = (
            db.query(models.Asistencia)
            .join(models.SesionClase)
            .filter(
                models.SesionClase.grupo_id == grupo_id,
                models.Asistencia.miembro_id == v.miembro_id,
                models.Asistencia.estado == "presente",
            )
            .count()
        )
        total_pagado = (
            db.query(models.Pago)
            .filter(
                models.Pago.grupo_id == grupo_id,
                models.Pago.miembro_id == v.miembro_id,
                models.Pago.direccion == "ingreso",
            )
            .with_entities(models.Pago.monto)
            .all()
        )
        abonado = sum(m[0] for m in total_pagado)

        if grupo.modalidad_cobro == "por_clase":
            devengado = clases_presentes * tarifa
        else:
            devengado = tarifa

        resultado.append(
            {
                "miembro_id": v.miembro_id,
                "nombre_completo": f"{v.miembro.nombre} {v.miembro.apellido}",
                "modalidad": grupo.modalidad_cobro,
                "tarifa_unitaria_o_periodo": tarifa,
                "clases_presente": clases_presentes,
                "monto_calculado": devengado,
                "total_abonado": abonado,
                "saldo_pendiente": max(devengado - abonado, 0.0),
            }
        )

    return {"grupo": grupo.nombre, "modalidad": grupo.modalidad_cobro, "miembros": resultado}
