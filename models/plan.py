
from pydantic import BaseModel, Field


class PlanBase(BaseModel):
    nombre: str = Field(
        min_length=1,
        max_length=100,
        description="Nombre del plan",
        examples=["Plan mensual"]
    )

    precio: float = Field(
        gt=0,
        le=99999999.99,
        description="Precio del plan en pesos",
        examples=[350.00]
    )

    duracion_dias: int = Field(
        gt=0,
        description="Duracion del plan en dias",
        examples=[30]
    )


class PlanCrear(PlanBase):
    pass


class Plan(PlanBase):
    id: int = Field(
        description="Identificador del plan",
        examples=[1]
    )
