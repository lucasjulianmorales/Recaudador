from datetime import date, datetime
from typing import Literal, Optional
from pydantic import BaseModel, ConfigDict, Field

ModalidadCobro = Literal["mensual", "semanal", "por_clase"]
EstadoAsistencia = Literal["presente", "ausente", "justificado"]
DireccionPago = Literal["ingreso", "egreso"]
MedioPago = Literal["mercadopago", "transferencia", "efectivo", "otro"]


class MiembroCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=120)
    apellido: str = Field(..., min_length=1, max_length=120)
    telefono: Optional[str] = None
    notas: Optional[str] = None
    activo: bool = True


class MiembroUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=1, max_length=120)
    apellido: Optional[str] = Field(None, min_length=1, max_length=120)
    telefono: Optional[str] = None
    notas: Optional[str] = None
    activo: Optional[bool] = None


class MiembroOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    apellido: str
    telefono: Optional[str]
    notas: Optional[str]
    activo: bool
    creado_en: datetime


class GrupoCreate(BaseModel):
    nombre: str = Field(..., min_length=1, max_length=120)
    modalidad_cobro: ModalidadCobro
    monto_base: float = Field(..., gt=0)
    activo: bool = True


class GrupoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    modalidad_cobro: ModalidadCobro
    monto_base: float
    activo: bool


class AsignarMiembroGrupo(BaseModel):
    miembro_id: int
    monto_personalizado: Optional[float] = Field(None, ge=0)


class SesionAsistenciaCreate(BaseModel):
    fecha: date
    tema: Optional[str] = None
    registros: list[dict]


class ActividadExtraCreate(BaseModel):
    titulo: str = Field(..., min_length=1, max_length=150)
    fecha: date
    descripcion: Optional[str] = None
    participantes: list[dict] = []


class ComprobanteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    pago_id: int
    nombre_original: str
    mime_type: str
    tamano_bytes: int
    subido_en: datetime


class PagoOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    direccion: DireccionPago
    concepto: str
    monto: float
    fecha_pago: date
    periodo: Optional[str]
    medio_pago: MedioPago
    notas: Optional[str]
    miembro_id: Optional[int]
    grupo_id: Optional[int]
    actividad_id: Optional[int]
    comprobantes: list[ComprobanteOut] = []
