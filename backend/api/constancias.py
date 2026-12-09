from fastapi import APIRouter, Depends, File, Response, UploadFile
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.constancias import PedirOtraRequest
from api.permisos import permission_check, usuario_habilitado
from dependencies import ConstanciaServiceDep, CurrentUserIdDep
from model import permisos as P
from model.constancias import Constancia
from services.reglas_constancias import MAX_BYTES

# #130: la constancia es un documento personal. Solo la ven su dueño y el ADMIN (RNF-03); nunca es pública.
router = APIRouter(tags=["Constancias"], dependencies=[Depends(HTTPBearer())])
ver = [Depends(usuario_habilitado), Depends(permission_check(P.VER_USUARIOS))]
validar = [Depends(usuario_habilitado), Depends(permission_check(P.VALIDAR_USUARIOS))]


def archivo(constancia: Constancia) -> Response:
    # no-store: el navegador no la guarda en la caché, por si la computadora es compartida.
    return Response(
        constancia.datos,
        media_type=constancia.tipo,
        headers={"Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff"},
    )


# Las de /me: un usuario PENDIENTE las necesita, así que no piden usuario_habilitado.
@router.get("/me/constancia", response_class=Response)
@protected
def ver_mi_constancia(service: ConstanciaServiceDep, me_id: CurrentUserIdDep) -> Response:
    return archivo(service.obtener(me_id))


@router.put("/me/constancia", status_code=204)
@protected
def subir_otra(service: ConstanciaServiceDep, me_id: CurrentUserIdDep, constancia: UploadFile = File(...)) -> None:
    # Lee un byte más que el máximo: alcanza para saber si se pasa, sin cargar un archivo enorme.
    service.reemplazar(me_id, constancia.file.read(MAX_BYTES + 1))


@router.get("/usuarios/{usuario_id}/constancia", response_class=Response, dependencies=ver)
@protected
def ver_constancia(usuario_id: int, service: ConstanciaServiceDep) -> Response:
    return archivo(service.obtener(usuario_id))


# RF-04: el ADMIN rechaza la constancia con un motivo; la cuenta sigue PENDIENTE para que suba otra.
@router.post("/usuarios/{usuario_id}/constancia/rechazo", status_code=204, dependencies=validar)
@protected
def pedir_otra(usuario_id: int, datos: PedirOtraRequest, service: ConstanciaServiceDep) -> None:
    service.pedir_otra(usuario_id, datos.motivo)
