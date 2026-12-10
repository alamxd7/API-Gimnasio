
from datetime import date
from pydantic import BaseModel, Field


class SocioBase(BaseModel):
    plan_id: int = Field(
        gt=0,
        description="Identificador del plan contratado",
        examples=[1]
    )

    nombre: str = Field(
        min_length=1,
        max_length=100,
        description="Nombre del socio",
        examples=["Juan Perez"]
    )

    fecha_inicio: date = Field(
        description="Fecha de inicio de la membresia",
        examples=["2026-12-10"]
    )

    activo: bool = Field(
        default=True,
        description="Estado de la membresia",
        examples=[True]
    )


class SocioCrear(SocioBase):
    pass


class Socio(SocioBase):
    id: int = Field(
        description="Identificador del socio",
        examples=[1]
    )
