from typing import Annotated, Literal

from fastapi import APIRouter, Depends, Query
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.alquileres import ReferenciaResponse
from api.model.historial import AlquilerFinalizadoResponse, HistorialResponse
from api.permisos import permission_check
from dependencies import CurrentUserIdDep, HistorialServiceDep
from model import permisos as P
from services.historial import Historial

router = APIRouter(tags=["Historial"], dependencies=[Depends(HTTPBearer())])
Offset = Annotated[int, Query(ge=0)]
Limit = Annotated[int, Query(ge=1, le=100)]


def a_respuesta(historial: Historial) -> HistorialResponse:
    return HistorialResponse(
        total=historial.total,
        cantidad=historial.cantidad,
        alquileres=[
            AlquilerFinalizadoResponse(
                **a.model_dump(),
                herramienta=ReferenciaResponse(id=a.herramienta_id, nombre=herramienta),
                otra_parte=ReferenciaResponse(id=parte_id, nombre=parte),
            )
            for a, herramienta, parte_id, parte in historial.alquileres
        ],
    )


# Cualquier usuario con sesión: solo ve lo suyo (RF-22).
@router.get("/me/historial")
@protected
def get_mi_historial(
    service: HistorialServiceDep,
    me_id: CurrentUserIdDep,
    como: Literal["propietario", "cliente"],
    offset: Offset = 0,
    limit: Limit = 20,
) -> HistorialResponse:
    return a_respuesta(service.de_usuario(me_id, como, offset, limit))


@router.get(
    "/herramientas/{herramienta_id}/historial", dependencies=[Depends(permission_check(P.PUBLICAR_HERRAMIENTAS))]
)
@protected
def get_historial_de_herramienta(
    herramienta_id: int, service: HistorialServiceDep, me_id: CurrentUserIdDep, offset: Offset = 0, limit: Limit = 20
) -> HistorialResponse:
    return a_respuesta(service.de_herramienta(herramienta_id, me_id, offset, limit))
