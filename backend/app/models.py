from datetime import date, datetime
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship
from .database import Base


class Miembro(Base):
    __tablename__ = "miembros"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(120), nullable=False)
    apellido = Column(String(120), nullable=False)
    telefono = Column(String(50), nullable=True)
    notas = Column(Text, nullable=True)
    activo = Column(Boolean, default=True, nullable=False)
    creado_en = Column(DateTime, default=datetime.utcnow, nullable=False)

    grupos = relationship("GrupoMiembro", back_populates="miembro", cascade="all, delete-orphan")
    asistencias = relationship("Asistencia", back_populates="miembro", cascade="all, delete-orphan")
    participaciones = relationship(
        "ActividadParticipante", back_populates="miembro", cascade="all, delete-orphan"
    )
    pagos = relationship("Pago", back_populates="miembro")


class Grupo(Base):
    __tablename__ = "grupos"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(120), nullable=False)
    modalidad_cobro = Column(String(20), nullable=False)  # mensual | semanal | por_clase
    monto_base = Column(Float, nullable=False)
    activo = Column(Boolean, default=True, nullable=False)

    miembros = relationship("GrupoMiembro", back_populates="grupo", cascade="all, delete-orphan")
    sesiones = relationship("SesionClase", back_populates="grupo", cascade="all, delete-orphan")


class GrupoMiembro(Base):
    __tablename__ = "grupo_miembros"
    __table_args__ = (UniqueConstraint("grupo_id", "miembro_id", name="uq_grupo_miembro"),)

    id = Column(Integer, primary_key=True, index=True)
    grupo_id = Column(Integer, ForeignKey("grupos.id", ondelete="CASCADE"), nullable=False)
    miembro_id = Column(Integer, ForeignKey("miembros.id", ondelete="CASCADE"), nullable=False)
    monto_personalizado = Column(Float, nullable=True)
    activo = Column(Boolean, default=True, nullable=False)
    fecha_alta = Column(Date, default=date.today, nullable=False)

    grupo = relationship("Grupo", back_populates="miembros")
    miembro = relationship("Miembro", back_populates="grupos")


class SesionClase(Base):
    __tablename__ = "sesiones_clase"
    __table_args__ = (UniqueConstraint("grupo_id", "fecha", name="uq_grupo_fecha_sesion"),)

    id = Column(Integer, primary_key=True, index=True)
    grupo_id = Column(Integer, ForeignKey("grupos.id", ondelete="CASCADE"), nullable=False)
    fecha = Column(Date, nullable=False)
    tema = Column(String(200), nullable=True)

    grupo = relationship("Grupo", back_populates="sesiones")
    asistencias = relationship("Asistencia", back_populates="sesion", cascade="all, delete-orphan")


class Asistencia(Base):
    __tablename__ = "asistencias"
    __table_args__ = (UniqueConstraint("sesion_id", "miembro_id", name="uq_sesion_miembro"),)

    id = Column(Integer, primary_key=True, index=True)
    sesion_id = Column(Integer, ForeignKey("sesiones_clase.id", ondelete="CASCADE"), nullable=False)
    miembro_id = Column(Integer, ForeignKey("miembros.id", ondelete="CASCADE"), nullable=False)
    estado = Column(String(20), default="presente", nullable=False)

    sesion = relationship("SesionClase", back_populates="asistencias")
    miembro = relationship("Miembro", back_populates="asistencias")


class ActividadExtra(Base):
    __tablename__ = "actividades_extra"

    id = Column(Integer, primary_key=True, index=True)
    titulo = Column(String(150), nullable=False)
    fecha = Column(Date, nullable=False)
    descripcion = Column(Text, nullable=True)

    participantes = relationship(
        "ActividadParticipante", back_populates="actividad", cascade="all, delete-orphan"
    )
    pagos = relationship("Pago", back_populates="actividad")


class ActividadParticipante(Base):
    __tablename__ = "actividad_participantes"
    __table_args__ = (
        UniqueConstraint("actividad_id", "miembro_id", name="uq_actividad_miembro"),
    )

    id = Column(Integer, primary_key=True, index=True)
    actividad_id = Column(
        Integer, ForeignKey("actividades_extra.id", ondelete="CASCADE"), nullable=False
    )
    miembro_id = Column(Integer, ForeignKey("miembros.id", ondelete="CASCADE"), nullable=False)
    aporte_acordado = Column(Float, default=0.0, nullable=False)

    actividad = relationship("ActividadExtra", back_populates="participantes")
    miembro = relationship("Miembro", back_populates="participaciones")


class Pago(Base):
    __tablename__ = "pagos"

    id = Column(Integer, primary_key=True, index=True)
    direccion = Column(String(10), nullable=False)  # ingreso | egreso
    concepto = Column(String(200), nullable=False)
    monto = Column(Float, nullable=False)
    fecha_pago = Column(Date, default=date.today, nullable=False)
    periodo = Column(String(50), nullable=True)
    medio_pago = Column(String(30), nullable=False)
    notas = Column(Text, nullable=True)

    miembro_id = Column(Integer, ForeignKey("miembros.id", ondelete="SET NULL"), nullable=True)
    grupo_id = Column(Integer, ForeignKey("grupos.id", ondelete="SET NULL"), nullable=True)
    actividad_id = Column(
        Integer, ForeignKey("actividades_extra.id", ondelete="SET NULL"), nullable=True
    )

    miembro = relationship("Miembro", back_populates="pagos")
    actividad = relationship("ActividadExtra", back_populates="pagos")
    comprobantes = relationship(
        "Comprobante", back_populates="pago", cascade="all, delete-orphan"
    )


class Comprobante(Base):
    __tablename__ = "comprobantes"

    id = Column(Integer, primary_key=True, index=True)
    pago_id = Column(Integer, ForeignKey("pagos.id", ondelete="CASCADE"), nullable=False)
    nombre_original = Column(String(255), nullable=False)
    nombre_archivo = Column(String(255), unique=True, nullable=False)
    mime_type = Column(String(100), nullable=False)
    tamano_bytes = Column(Integer, nullable=False)
    subido_en = Column(DateTime, default=datetime.utcnow, nullable=False)

    pago = relationship("Pago", back_populates="comprobantes")
