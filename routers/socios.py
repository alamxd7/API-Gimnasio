from fastapi import APIRouter, HTTPException, Path, Response
from psycopg.errors import ForeignKeyViolation

from database import conectar
from models.socio import Socio, SocioCrear

router = APIRouter(
    prefix="/socios",
    tags=["Socios"]
)


# 1. Listar todos los socios
@router.get(
    "",
    response_model=list[Socio],
    summary="Listar socios",
    description="Devuelve todos los socios registrados.",
    responses={
        200: {"description": "Lista de socios"}
    }
)
def listar_socios():
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute("SELECT * FROM socios ORDER BY id")
            return cursor.fetchall()


# 2. Obtener un socio por ID
@router.get(
    "/{id}",
    response_model=Socio,
    summary="Obtener socio",
    description="Devuelve los datos de un socio por su ID.",
    responses={
        200: {"description": "Socio encontrado"},
        404: {"description": "Socio no encontrado"},
        422: {"description": "ID invalido"}
    }
)
def obtener_socio(id: int = Path(..., gt=0, description="ID del socio")):
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT * FROM socios WHERE id = %s",
                (id,)
            )

            socio = cursor.fetchone()

            if not socio:
                raise HTTPException(404, "Socio no encontrado")

            return socio


# 3. Crear un socio
@router.post(
    "",
    response_model=Socio,
    status_code=201,
    summary="Crear socio",
    description="Registra un socio asociado a un plan existente.",
    responses={
        201: {"description": "Socio creado"},
        404: {"description": "Plan no encontrado"},
        422: {"description": "Datos invalidos"}
    }
)
def crear_socio(socio: SocioCrear):
    try:
        with conectar() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    INSERT INTO socios
                    (plan_id, nombre, fecha_inicio, activo)
                    VALUES (%s, %s, %s, %s)
                    RETURNING *
                    """,
                    (
                        socio.plan_id,
                        socio.nombre,
                        socio.fecha_inicio,
                        socio.activo
                    )
                )

                return cursor.fetchone()

    except ForeignKeyViolation:
        raise HTTPException(404, "Plan no encontrado")


# 4. Actualizar un socio
@router.put(
    "/{id}",
    response_model=Socio,
    summary="Actualizar socio",
    description="Modifica los datos y el plan de un socio existente.",
    responses={
        200: {"description": "Socio actualizado"},
        404: {"description": "Socio o plan no encontrado"},
        422: {"description": "Datos invalidos"}
    }
)
def actualizar_socio(
    socio: SocioCrear,
    id: int = Path(..., gt=0, description="ID del socio")
):
    try:
        with conectar() as conexion:
            with conexion.cursor() as cursor:
                cursor.execute(
                    """
                    UPDATE socios
                    SET plan_id = %s,
                        nombre = %s,
                        fecha_inicio = %s,
                        activo = %s
                    WHERE id = %s
                    RETURNING *
                    """,
                    (
                        socio.plan_id,
                        socio.nombre,
                        socio.fecha_inicio,
                        socio.activo,
                        id
                    )
                )

                resultado = cursor.fetchone()

                if not resultado:
                    raise HTTPException(404, "Socio no encontrado")

                return resultado

    except ForeignKeyViolation:
        raise HTTPException(404, "Plan no encontrado")


# 5. Eliminar un socio
@router.delete(
    "/{id}",
    status_code=204,
    response_model=None,
    summary="Eliminar socio",
    description="Elimina un socio registrado mediante su ID.",
    responses={
        204: {"description": "Socio eliminado"},
        404: {"description": "Socio no encontrado"},
        422: {"description": "ID invalido"}
    }
)
def eliminar_socio(id: int = Path(..., gt=0, description="ID del socio")):
    with conectar() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                "DELETE FROM socios WHERE id = %s RETURNING id",
                (id,)
            )

            if not cursor.fetchone():
                raise HTTPException(404, "Socio no encontrado")

    return Response(status_code=204)
