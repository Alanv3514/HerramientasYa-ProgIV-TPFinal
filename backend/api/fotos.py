from fastapi import APIRouter, Depends, File, Response, UploadFile
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.herramientas import FotoResponse
from api.permisos import permission_check, usuario_habilitado
from dependencies import CurrentUserIdDep, FotoServiceDep
from model import permisos as P
from model.herramientas import FotoHerramienta
from services.reglas_fotos import MAX_BYTES

router = APIRouter(tags=["Fotos"])
propietario_habilitado = [
    Depends(HTTPBearer()),
    Depends(permission_check(P.PUBLICAR_HERRAMIENTAS)),
    Depends(usuario_habilitado),
]


@router.post(
    "/herramientas/{herramienta_id}/fotos",
    response_model=FotoResponse,
    status_code=201,
    dependencies=propietario_habilitado,
)
@protected
def subir_foto(
    herramienta_id: int, service: FotoServiceDep, me_id: CurrentUserIdDep, archivo: UploadFile = File(...)
) -> FotoHerramienta:
    # Lee un byte más que el máximo: alcanza para saber si se pasa, sin cargar un archivo enorme.
    return service.subir(herramienta_id, me_id, archivo.file.read(MAX_BYTES + 1))


@router.delete("/herramientas/{herramienta_id}/fotos/{foto_id}", status_code=204, dependencies=propietario_habilitado)
@protected
def borrar_foto(herramienta_id: int, foto_id: int, service: FotoServiceDep, me_id: CurrentUserIdDep) -> None:
    service.borrar(herramienta_id, foto_id, me_id)


# Pública, como el catálogo que la muestra. El nombre es un uuid: no se puede adivinar.
@router.get("/fotos/{archivo}", response_class=Response)
def ver_foto(archivo: str, service: FotoServiceDep) -> Response:
    foto = service.obtener(archivo)
    # El contenido de una foto no cambia nunca: el navegador la puede guardar sin volver a pedirla.
    return Response(foto.datos, media_type=foto.tipo, headers={"Cache-Control": "public, max-age=31536000, immutable"})
