from collections.abc import Sequence
from datetime import date
from decimal import Decimal
from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Response, UploadFile
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.calificaciones import PromedioResponse
from api.model.herramientas import (
    CreateHerramientaRequest,
    CreateHerramientaResponse,
    HerramientaCatalogoResponse,
    HerramientaDetalleResponse,
    MiHerramientaResponse,
    UpdateHerramientaRequest,
)
from api.permisos import permission_check, usuario_habilitado
from dependencies import CalificacionServiceDep, CurrentUserIdDep, HerramientaServiceDep, OptionalUserDep
from model import permisos as P
from model.herramientas import Herramienta, HerramientaBase
from services.herramientas import RangoFechas
from services.reglas_fotos import MAX_BYTES, MAX_FOTOS, MIN_FOTOS

router = APIRouter(tags=["Herramientas"])
# Publicar y editar exige rol PROPIETARIO y cuenta validada (RN-10, RNF-03).
propietario_habilitado = [
    Depends(HTTPBearer()),
    Depends(permission_check(P.PUBLICAR_HERRAMIENTAS)),
    Depends(usuario_habilitado),
]


def rango_disponibilidad(
    desde: date | None = None,
    hasta: date | None = None,
) -> RangoFechas | None:
    # RF-13: el filtro por fechas va con las dos puntas y en orden.
    if (desde is None) != (hasta is None):
        raise HTTPException(status_code=422, detail="Indicá desde y hasta juntos")
    if desde is not None and hasta is not None and desde > hasta:
        raise HTTPException(status_code=422, detail="La fecha desde no puede ser posterior a hasta")
    return RangoFechas(desde, hasta) if desde is not None and hasta is not None else None


RangoFechasDep = Annotated[RangoFechas | None, Depends(rango_disponibilidad)]


# Público (RF-12, RF-13): el catálogo que ve cualquiera.
@router.get("/herramientas", response_model=Sequence[HerramientaCatalogoResponse])
def get_catalogo(
    response: Response,
    service: HerramientaServiceDep,
    calificaciones: CalificacionServiceDep,
    rango: RangoFechasDep,
    q: str | None = None,
    categoria: int | None = None,
    carrera: int | None = None,
    # #144: las publicaciones de una persona. Las mismas condiciones del catálogo: solo lo que cualquiera puede ver.
    propietario: int | None = None,
    precio_min: Annotated[Decimal | None, Query(alias="min")] = None,
    precio_max: Annotated[Decimal | None, Query(alias="max")] = None,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> list[HerramientaCatalogoResponse]:
    pagina = service.get_catalogo(
        q=q,
        categoria_id=categoria,
        carrera_id=carrera,
        propietario_id=propietario,
        precio_min=precio_min,
        precio_max=precio_max,
        rango=rango,
        offset=offset,
        limit=limit,
    )
    # #84: el total va en un encabezado para no cambiar el contrato, que sigue siendo una lista.
    response.headers["X-Total-Count"] = str(pagina.total)
    # #37: la reputación de los propietarios de toda la página, en una sola consulta (RNF-09).
    reputaciones = calificaciones.promedios_de({h.propietario_id for h in pagina.herramientas}, P.PROPIETARIO)
    return [
        HerramientaCatalogoResponse.desde(h, PromedioResponse.desde(reputaciones.get(h.propietario_id)))
        for h in pagina.herramientas
    ]


# Público (RF-14): detalle con fechas ocupadas. Si está oculta, solo la ve el dueño (RF-23).
@router.get("/herramientas/{herramienta_id}", response_model=HerramientaDetalleResponse)
def get_detalle(
    herramienta_id: int,
    service: HerramientaServiceDep,
    calificaciones: CalificacionServiceDep,
    usuario: OptionalUserDep,
) -> HerramientaDetalleResponse:
    detalle = service.get_detalle(herramienta_id, usuario.id if usuario else None)
    propietario_id = detalle.herramienta.propietario_id
    reputacion = calificaciones.promedios_de([propietario_id], P.PROPIETARIO).get(propietario_id)
    return HerramientaDetalleResponse.desde(detalle.herramienta, detalle.ocupados, PromedioResponse.desde(reputacion))


# RF-11: las propias, incluidas inactivas y ocultas. Paginado (RNF-07).
@router.get(
    "/me/herramientas",
    response_model=Sequence[MiHerramientaResponse],
    dependencies=propietario_habilitado,
)
@protected
def get_mis_herramientas(
    service: HerramientaServiceDep,
    me_id: CurrentUserIdDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Sequence[MiHerramientaResponse]:
    items = service.get_mis_herramientas(me_id, offset=offset, limit=limit)
    return [MiHerramientaResponse.desde(item.herramienta, item.solicitudes_pendientes) for item in items]


@router.post(
    "/herramientas", response_model=CreateHerramientaResponse, status_code=201, dependencies=propietario_habilitado
)
@protected
def crear_herramienta(
    req: Annotated[CreateHerramientaRequest, Form()],
    # #143: multipart/form-data, porque se publica con sus fotos: de 1 a 3 (RF-08), si no, 422.
    fotos: Annotated[list[UploadFile], File(min_length=MIN_FOTOS, max_length=MAX_FOTOS)],
    service: HerramientaServiceDep,
    me_id: CurrentUserIdDep,
) -> Herramienta:
    base = HerramientaBase(**req.model_dump(exclude={"carreras"}))
    # Lee un byte más que el máximo: alcanza para saber si se pasa, sin cargar un archivo enorme.
    return service.crear(base, me_id, req.carreras, [foto.file.read(MAX_BYTES + 1) for foto in fotos])


@router.patch(
    "/herramientas/{herramienta_id}",
    response_model=CreateHerramientaResponse,
    dependencies=propietario_habilitado,
)
@protected
def editar_herramienta(
    herramienta_id: int,
    req: UpdateHerramientaRequest,
    service: HerramientaServiceDep,
    me_id: CurrentUserIdDep,
) -> Herramienta:
    herramienta = service.get_herramienta_by_id(herramienta_id)
    if not herramienta:
        raise HTTPException(status_code=404, detail="Herramienta no encontrada")
    base = HerramientaBase(**req.model_dump(exclude={"carreras", "estado"}))
    return service.editar(herramienta, base, req.carreras, req.estado, me_id)
