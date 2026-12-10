from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from sqlalchemy import or_
from sqlalchemy.orm import selectinload
from sqlmodel import col, func, select

from dependencies import SessionDep
from model.alquileres import OCUPADOS, Alquiler
from model.carreras import Carrera
from model.herramientas import EstadoHerramienta, FotoHerramienta, Herramienta, HerramientaBase, HerramientaCarrera
from model.usuarios import EstadoUsuario, Usuario

# Las fotos se cargan sin sus bytes: para armar la URL alcanza con el id y el nombre del archivo.
FOTOS_SIN_BYTES = selectinload(Herramienta.fotos).load_only(
    FotoHerramienta.id, FotoHerramienta.archivo, FotoHerramienta.orden
)



@dataclass(frozen=True)
class FiltrosCatalogo:
    q: str | None = None
    categoria_id: int | None = None
    carrera_id: int | None = None
    propietario_id: int | None = None  # #144: las publicaciones de una persona, en su perfil público
    precio_min: Decimal | None = None
    precio_max: Decimal | None = None
    desde: date | None = None
    hasta: date | None = None


def condiciones_catalogo(filtros: FiltrosCatalogo) -> list:
    """Las condiciones del catálogo, compartidas por el listado y por el total (#84)."""
    # RF-12/RN-02: solo ACTIVA, no ocultas y de propietarios VALIDADO.
    condiciones = [
        Herramienta.estado == EstadoHerramienta.ACTIVA,
        Herramienta.oculta.is_(False),
        Herramienta.propietario.has(Usuario.estado == EstadoUsuario.VALIDADO),
    ]
    if filtros.q:
        # autoescape: un % o un _ que escribe el usuario se busca tal cual, no como comodín de SQL.
        condiciones.append(
            or_(
                Herramienta.nombre.icontains(filtros.q, autoescape=True),
                Herramienta.descripcion.icontains(filtros.q, autoescape=True),
                Herramienta.materias.icontains(filtros.q, autoescape=True),
            )
        )
    if filtros.categoria_id is not None:
        condiciones.append(Herramienta.categoria_id == filtros.categoria_id)
    if filtros.carrera_id is not None:
        # EXISTS: la relación N-N no duplica filas (RNF-08).
        condiciones.append(Herramienta.carreras.any(Carrera.id == filtros.carrera_id))
    if filtros.propietario_id is not None:
        condiciones.append(Herramienta.propietario_id == filtros.propietario_id)
    if filtros.precio_min is not None:
        condiciones.append(Herramienta.precio_dia >= filtros.precio_min)
    if filtros.precio_max is not None:
        condiciones.append(Herramienta.precio_dia <= filtros.precio_max)
    if filtros.desde is not None and filtros.hasta is not None:
        # RF-13: descarta las que tienen un alquiler activo que pisa el rango (RN-04).
        ocupada = (
            select(Alquiler.id)
            .where(
                Alquiler.herramienta_id == Herramienta.id,
                Alquiler.fecha_inicio <= filtros.hasta,
                Alquiler.fecha_fin >= filtros.desde,
                col(Alquiler.estado).in_(OCUPADOS),
            )
            .exists()
        )
        condiciones.append(~ocupada)
    return condiciones

class HerramientaRepository:
    def __init__(self, session: SessionDep):
        self.session = session

    def get_by_id(self, herramienta_id: int) -> Herramienta | None:
        statement = (
            select(Herramienta)
            .where(Herramienta.id == herramienta_id)
            .options(
                selectinload(Herramienta.categoria),
                selectinload(Herramienta.carreras),
                FOTOS_SIN_BYTES,
                selectinload(Herramienta.propietario),
            )
        )
        return self.session.exec(statement).first()

    def create_herramienta(
        self, base: HerramientaBase, propietario_id: int, carreras: Sequence[Carrera], fotos: Sequence[FotoHerramienta]
    ) -> Herramienta:
        # #143: la herramienta y sus fotos en un solo commit: o se guarda todo, o nada.
        herramienta = Herramienta(
            **base.model_dump(), propietario_id=propietario_id, carreras=list(carreras), fotos=list(fotos)
        )
        self.session.add(herramienta)
        self.session.commit()
        self.session.refresh(herramienta)
        return herramienta

    def update_herramienta(
        self,
        herramienta: Herramienta,
        base: HerramientaBase,
        carreras: Sequence[Carrera],
        estado: EstadoHerramienta | None = None,
    ) -> Herramienta:
        for campo, valor in base.model_dump().items():
            setattr(herramienta, campo, valor)
        herramienta.carreras = list(carreras)
        if estado is not None:
            herramienta.estado = estado
        self.session.add(herramienta)
        self.session.commit()
        self.session.refresh(herramienta)
        return herramienta

    def get_catalogo(self, filtros: FiltrosCatalogo, *, offset: int = 0, limit: int = 20) -> Sequence[Herramienta]:
        statement = (
            select(Herramienta)
            .where(*condiciones_catalogo(filtros))
            .options(
                selectinload(Herramienta.categoria),
                selectinload(Herramienta.carreras),
                FOTOS_SIN_BYTES,
                selectinload(Herramienta.propietario),
            )
            .order_by(Herramienta.creado_en.desc(), Herramienta.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return self.session.exec(statement).all()

    def contar_catalogo(self, filtros: FiltrosCatalogo) -> int:
        # RNF-08: COUNT en SQL con las mismas condiciones que el listado, sin traer las filas.
        statement = select(func.count()).select_from(Herramienta).where(*condiciones_catalogo(filtros))
        return self.session.exec(statement).one()

    def get_by_propietario(
        self, propietario_id: int, *, offset: int = 0, limit: int = 20
    ) -> Sequence[Herramienta]:
        # RF-11: todas las del dueño, incluidas las inactivas y las ocultas.
        statement = (
            select(Herramienta)
            .where(Herramienta.propietario_id == propietario_id)
            .options(
                selectinload(Herramienta.categoria),
                selectinload(Herramienta.carreras),
                FOTOS_SIN_BYTES,
            )
            .order_by(Herramienta.creado_en.desc(), Herramienta.id.desc())
            .offset(offset)
            .limit(limit)
        )
        return self.session.exec(statement).all()

    def fetch_para_moderar(self, oculta: bool | None, q: str | None, offset: int, limit: int) -> Sequence[Herramienta]:
        # RF-23: el ADMIN ve todas, también las ocultas, que el catálogo no muestra.
        statement = (
            select(Herramienta)
            .options(selectinload(Herramienta.propietario), selectinload(Herramienta.categoria))
            .order_by(Herramienta.creado_en.desc(), Herramienta.id.desc())
            .offset(offset)
            .limit(limit)
        )
        if oculta is not None:
            statement = statement.where(Herramienta.oculta.is_(oculta))
        if q:
            statement = statement.where(Herramienta.nombre.icontains(q, autoescape=True))
        return self.session.exec(statement).all()

    def update_moderacion(self, herramienta: Herramienta, oculta: bool, motivo: str | None) -> Herramienta:
        herramienta.oculta = oculta
        herramienta.motivo_oculta = motivo
        self.session.add(herramienta)
        self.session.commit()
        self.session.refresh(herramienta)
        return herramienta

    def contar_por_categoria(self, categoria_id: int) -> int:
        statement = select(func.count()).select_from(Herramienta).where(Herramienta.categoria_id == categoria_id)
        return self.session.exec(statement).one()

    def contar_por_carrera(self, carrera_id: int) -> int:
        # El conteo lo hace la base, no Python (RNF-08).
        statement = (
            select(func.count())
            .select_from(HerramientaCarrera)
            .where(HerramientaCarrera.carrera_id == carrera_id)
        )
        return self.session.exec(statement).one()
