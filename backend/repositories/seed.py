import logging

from sqlmodel import Session, select

from model.carreras import Carrera
from model.permisos import ADMIN, ROL_PERMISOS
from model.roles import Permission, Role
from model.usuarios import EstadoUsuario, Usuario
from utils.hash import hash_password

# El logger de uvicorn: es el que muestra la consola de la API, también en Docker y en Vercel.
logger = logging.getLogger("uvicorn.error")

# RF-24: carga inicial; después el ADMIN agrega o edita las que falten.
# Salen de la propuesta. El grupo las confirma antes de cerrar la #10.
CARRERAS_INICIALES = [
    "Arquitectura",
    "Diseño Industrial",
    "Electricidad",
    "Electrónica",
    "Mecánica",
    "Programación",
]


def seed_roles_y_permisos(session: Session) -> None:
    # Idempotente: crea solo lo que falta, así sumar un permiso no requiere borrar la base.
    existentes = {p.name: p for p in session.exec(select(Permission)).all()}
    for nombre in {p for permisos in ROL_PERMISOS.values() for p in permisos}:
        if nombre not in existentes:
            existentes[nombre] = Permission(name=nombre)
            session.add(existentes[nombre])

    roles = {r.name: r for r in session.exec(select(Role)).all()}
    for rol, permisos in ROL_PERMISOS.items():
        role = roles.get(rol) or Role(name=rol)
        role.permissions = [existentes[p] for p in permisos]
        session.add(role)
    session.commit()


def seed_carreras(session: Session) -> None:
    # Idempotente: carga la lista solo si la tabla está vacía. Así no vuelve a crear
    # una carrera que el ADMIN renombró o borró (RF-24).
    if session.exec(select(Carrera)).first() is not None:
        return
    for nombre in CARRERAS_INICIALES:
        session.add(Carrera(nombre=nombre))
    session.commit()


def seed_admin(session: Session, email: str | None, password: str | None) -> Usuario | None:
    """#132: crea el ADMIN por defecto con ADMIN_EMAIL y ADMIN_PASSWORD del .env. Devuelve el creado, o None."""
    if not email or not password:
        return None  # sin las variables no se crea nada
    # Si ya existe no se toca: así no se pisa la contraseña de un ADMIN que la cambió.
    if session.exec(select(Usuario).where(Usuario.email == email)).first() is not None:
        return None
    # Los mismos límites que el registro (RF-01 y bcrypt). El log nunca muestra la contraseña (RNF-01).
    if len(password) < 8 or len(password.encode()) > 72:
        logger.warning("ADMIN_PASSWORD debe tener entre 8 caracteres y 72 bytes: no se creó el ADMIN por defecto")
        return None
    carrera = session.exec(select(Carrera)).first()  # el usuario pide una carrera; el ADMIN no alquila
    admin = Usuario(nombre="Administración", apellido="Herramientas Ya", email=email, telefono="-",
                    carrera_id=carrera.id, legajo="-", password_hash=hash_password(password),
                    estado=EstadoUsuario.VALIDADO)
    admin.roles = [session.exec(select(Role).where(Role.name == ADMIN)).one()]
    session.add(admin)
    session.commit()
    session.refresh(admin)
    logger.info("Se creó el ADMIN por defecto (%s)", email)
    return admin
