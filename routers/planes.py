from fastapi import APIRouter, HTTPException, Path, Response
from psycopg.errors import ForeignKeyViolation

from database import conectar
from models.plan import Plan, PlanCrear
from models.socio import Socio

router = APIRouter(
    prefix="/planes",
    tags=["Planes"]
)


# 1. Listar todos los planes
@router.get(
    "",
    response_model=list[Plan],
    summary="Listar planes",
    description="Devuelve todos los planes registrados.",
    responses={
        200: {"description": "Lista de planes"}
    }
)
def listar_planes():
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT * FROM planes ORDER BY id")
            return cursor.fetchall()


# 2. Obtener un plan por ID
@router.get(
    "/{id}",
    response_model=Plan,
    summary="Obtener plan",
    description="Devuelve un plan por su ID. Si no existe, responde 404.",
    responses={
        200: {"description": "Plan encontrado"},
        404: {"description": "Plan no encontrado"},
        422: {"description": "ID invalido"}
    }
)
def obtener_plan(id: int = Path(..., gt=0, description="ID del plan")):
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM planes WHERE id = %s",
                (id,)
            )

            plan = cursor.fetchone()

            if not plan:
                raise HTTPException(404, "Plan no encontrado")

            return plan


# 3. Crear un plan
@router.post(
    "",
    response_model=Plan,
    status_code=201,
    summary="Crear plan",
    description="Registra un plan con nombre, precio y duracion.",
    responses={
        201: {"description": "Plan creado correctamente"},
        422: {"description": "Datos invalidos"}
    }
)
def crear_plan(plan: PlanCrear):
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO planes (nombre, precio, duracion_dias)
                VALUES (%s, %s, %s)
                RETURNING *
                """,
                (plan.nombre, plan.precio, plan.duracion_dias)
            )

            return cursor.fetchone()


# 4. Actualizar un plan
@router.put(
    "/{id}",
    response_model=Plan,
    summary="Actualizar plan",
    description="Modifica los datos de un plan existente.",
    responses={
        200: {"description": "Plan actualizado"},
        404: {"description": "Plan no encontrado"},
        422: {"description": "Datos invalidos"}
    }
)
def actualizar_plan(
    plan: PlanCrear,
    id: int = Path(..., gt=0, description="ID del plan")
):
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                """
                UPDATE planes
                SET nombre = %s,
                    precio = %s,
                    duracion_dias = %s
                WHERE id = %s
                RETURNING *
                """,
                (plan.nombre, plan.precio, plan.duracion_dias, id)
            )

            resultado = cursor.fetchone()

            if not resultado:
                raise HTTPException(404, "Plan no encontrado")

            return resultado


# 5. Eliminar un plan
@router.delete(
    "/{id}",
    status_code=204,
    response_model=None,
    summary="Eliminar plan",
    description="Elimina un plan si no tiene socios asociados.",
    responses={
        204: {"description": "Plan eliminado"},
        404: {"description": "Plan no encontrado"},
        409: {"description": "El plan tiene socios asociados"},
        422: {"description": "ID invalido"}
    }
)
def eliminar_plan(id: int = Path(..., gt=0, description="ID del plan")):
    try:
        with conectar() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    "DELETE FROM planes WHERE id = %s RETURNING id",
                    (id,)
                )

                if not cursor.fetchone():
                    raise HTTPException(404, "Plan no encontrado")

    except ForeignKeyViolation:
        raise HTTPException(
            409,
            "No se puede eliminar un plan con socios asociados"
        )

    return Response(status_code=204)


# 6. Endpoint anidado
@router.get(
    "/{id}/socios",
    response_model=list[Socio],
    summary="Listar socios de un plan",
    description="Devuelve los socios asociados a un plan especifico.",
    responses={
        200: {"description": "Lista de socios del plan"},
        404: {"description": "Plan no encontrado"},
        422: {"description": "ID invalido"}
    }
)
def socios_del_plan(id: int = Path(..., gt=0, description="ID del plan")):
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT id FROM planes WHERE id = %s",
                (id,)
            )

            if not cursor.fetchone():
                raise HTTPException(404, "Plan no encontrado")

            cursor.execute(
                "SELECT * FROM socios WHERE plan_id = %s ORDER BY id",
                (id,)
            )

            return cursor.fetchall()
