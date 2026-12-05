from collections.abc import Sequence
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPBearer

from api.middlewares.protected import protected
from api.model.categorias import (
    CreateCategoriaRequest,
    CreateCategoriaResponse,
    DeleteCategoriaResponse,
    GetCategoriaResponse,
)
from api.permisos import permission_check
from dependencies import CategoriaServiceDep
from model import permisos as P
from model.categorias import Categoria, CategoriaBase

router = APIRouter(tags=["Categorías"])
# HTTPBearer muestra el candado en /docs. La escritura es solo del ADMIN (RF-06).
solo_admin = [Depends(HTTPBearer()), Depends(permission_check(P.GESTIONAR_CATEGORIAS))]


# Pública: el catálogo la usa para filtrar (RF-12, RF-13).
@router.get("/categorias", response_model=Sequence[GetCategoriaResponse])
def get_categorias(
    service: CategoriaServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
) -> Sequence[Categoria]:
    return service.get_categorias(offset, limit)


@router.post("/categorias", response_model=CreateCategoriaResponse, status_code=201, dependencies=solo_admin)
@protected
def create_categoria(req: CreateCategoriaRequest, service: CategoriaServiceDep) -> Categoria:
    return service.create_categoria(CategoriaBase(nombre=req.nombre, descripcion=req.descripcion))


@router.patch("/categorias/{categoria_id}", response_model=CreateCategoriaResponse, dependencies=solo_admin)
@protected
def update_categoria(categoria_id: int, req: CreateCategoriaRequest, service: CategoriaServiceDep) -> Categoria:
    categoria = service.get_categoria_by_id(categoria_id)
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    return service.update_categoria(categoria, CategoriaBase(nombre=req.nombre, descripcion=req.descripcion))


@router.delete("/categorias/{categoria_id}", response_model=DeleteCategoriaResponse, dependencies=solo_admin)
@protected
def delete_categoria(categoria_id: int, service: CategoriaServiceDep) -> DeleteCategoriaResponse:
    categoria = service.get_categoria_by_id(categoria_id)
    if not categoria:
        raise HTTPException(status_code=404, detail="Categoría no encontrada")
    service.delete_categoria(categoria)
    return DeleteCategoriaResponse(msg="Categoría borrada")
