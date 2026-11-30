from api.model.registro import RegistroRequest
from model.usuarios import Usuario
from repositories.registro import RegistroRepository
from services.errores import ReglaDeNegocioError
from utils.hash import hash_password


def registrar_usuario(datos: RegistroRequest, repo: RegistroRepository) -> int:
    if not repo.existe_carrera(datos.carrera_id):
        raise ReglaDeNegocioError("La carrera elegida no existe")
    roles = repo.roles_por_nombre(datos.roles)
    if len(roles) != len(datos.roles):
        raise ReglaDeNegocioError("El rol elegido no está disponible")
    usuario = Usuario(
        **datos.model_dump(exclude={"roles", "password"}),
        password_hash=hash_password(datos.password.get_secret_value()),
    )
    usuario.roles = roles
    return repo.guardar(usuario)
