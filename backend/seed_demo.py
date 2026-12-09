"""Datos de demo para la mesa. Se cargan al iniciar, solo con SEED_DEMO=true.

Crea un ADMIN con una contraseña que está en el README: nunca activarlo en un sitio público.
"""

from datetime import timedelta
from decimal import Decimal

from sqlmodel import Session, select

from model import permisos as P
from model.alquileres import Alquiler, HistorialEstadoAlquiler
from model.alquileres import EstadoAlquiler as E
from model.calificaciones import Calificacion
from model.carreras import Carrera
from model.categorias import Categoria
from model.constancias import Constancia
from model.herramientas import Conservacion, EstadoHerramienta, Herramienta
from model.roles import Role
from model.usuarios import EstadoUsuario, Usuario
from services.reglas_alquileres import calcular_costo, calcular_recargo
from utils.fechas import fecha_de_hoy
from utils.hash import hash_password
from utils.pdf import pdf_con_texto

PASSWORD = "demo1234"
ADMIN = "admin@example.com"  # example.com está reservado para ejemplos: no es el email de nadie

# clave: (nombre, apellido, rol, estado)
USUARIOS = {
    "admin": ("Ana", "Ruiz", P.ADMIN, EstadoUsuario.VALIDADO),
    "propietario1": ("Sofía", "Giménez", P.PROPIETARIO, EstadoUsuario.VALIDADO),
    "propietario2": ("Martín", "Peralta", P.PROPIETARIO, EstadoUsuario.VALIDADO),
    "cliente1": ("Lucía", "Ferreyra", P.CLIENTE, EstadoUsuario.VALIDADO),
    "cliente2": ("Tomás", "Molina", P.CLIENTE, EstadoUsuario.VALIDADO),
    "pendiente": ("Nicolás", "Sosa", P.CLIENTE, EstadoUsuario.PENDIENTE),
}

MEDICION, SOLDADURA, ELECTRICAS, DIBUJO, ROBOTICA = (
    "Medición", "Soldadura", "Herramientas eléctricas", "Dibujo y maquetas", "Programación y robótica"
)
ELECTRONICA, ELECTRICIDAD, MECANICA, ARQUITECTURA, DISENIO, PROGRAMACION = (
    "Electrónica", "Electricidad", "Mecánica", "Arquitectura", "Diseño Industrial", "Programación"
)

# (nombre, descripción, categoría, carreras, materias, precio por día, depósito)
HERRAMIENTAS = [
    ("Multímetro digital UNI-T UT61E", "Con puntas, termocupla y estuche.", MEDICION, [ELECTRONICA, ELECTRICIDAD],
     "Electrónica I, Mediciones", 1500, 12000),
    ("Osciloscopio Hantek DSO5102P", "100 MHz, 2 canales. Incluye dos puntas.", MEDICION, [ELECTRONICA],
     "Electrónica II, Mediciones", 6500, 80000),
    ("Calibre digital 150 mm", "Acero inoxidable, precisión de 0,01 mm.", MEDICION, [MECANICA, DISENIO],
     "Metrología", 900, 8000),
    ("Micrómetro exterior 0-25 mm", "Con estuche y llave de ajuste.", MEDICION, [MECANICA], "Metrología", 1100, 10000),
    ("Pinza amperométrica", "Mide hasta 600 A en alterna y continua.", MEDICION, [ELECTRICIDAD],
     "Instalaciones eléctricas", 1800, 15000),
    ("Nivel láser autonivelante", "Líneas cruzadas, alcance de 15 m. Con trípode.", MEDICION, [ARQUITECTURA],
     "Construcciones", 3500, 35000),
    ("Estación de soldado 60 W", "Temperatura regulable. Trae tres puntas.", SOLDADURA, [ELECTRONICA],
     "Taller de soldadura", 2200, 20000),
    ("Soldador tipo lápiz 40 W", "Ideal para prácticas simples. Con soporte.", SOLDADURA, [ELECTRONICA, ELECTRICIDAD],
     "Electrónica I", 700, 4000),
    ("Soldadora inverter 160 A", "Para electrodo de hasta 4 mm. Incluye máscara.", SOLDADURA, [MECANICA],
     "Taller de soldadura", 5500, 60000),
    ("Pistola de aire caliente", "Para soldadura de superficie. Cuatro boquillas.", SOLDADURA, [ELECTRONICA],
     None, 2000, 15000),
    ("Taladro percutor 750 W", "Con maletín y juego de mechas.", ELECTRICAS, [MECANICA, ARQUITECTURA],
     None, 2500, 25000),
    ("Amoladora angular 115 mm", "Con dos discos de corte y protector.", ELECTRICAS, [MECANICA], None, 2300, 22000),
    ("Sierra caladora 500 W", "Corta madera de hasta 65 mm.", ELECTRICAS, [DISENIO, ARQUITECTURA],
     "Maquetas, Taller", 2400, 22000),
    ("Minitorno con accesorios", "Para grabar, pulir y cortar piezas chicas.", ELECTRICAS, [DISENIO, MECANICA],
     "Taller", 1900, 18000),
    ("Atornillador inalámbrico 12 V", "Dos baterías y cargador.", ELECTRICAS, [ELECTRICIDAD, ARQUITECTURA],
     None, 1800, 18000),
    ("Tablero de dibujo A2", "Con paralela y patas regulables.", DIBUJO, [ARQUITECTURA, DISENIO],
     "Sistemas de representación", 1600, 14000),
    ("Cortadora de telgopor", "Hilo caliente, para maquetas y prototipos.", DIBUJO, [ARQUITECTURA, DISENIO],
     "Maquetas", 1300, 9000),
    ("Juego de escalímetros y plantillas", "Escalímetro triangular y cinco plantillas.", DIBUJO, [ARQUITECTURA],
     "Sistemas de representación", 600, 3000),
    ("Impresora 3D Ender 3", "Área de 22 × 22 × 25 cm. Filamento aparte.", ROBOTICA, [DISENIO, MECANICA, PROGRAMACION],
     "Prototipado", 7500, 95000),
    ("Kit Arduino Uno con sensores", "Placa, protoboard, cables y 20 módulos.", ROBOTICA, [PROGRAMACION, ELECTRONICA],
     "Robótica, Programación I", 1700, 13000),
    ("Raspberry Pi 4 de 4 GB", "Con fuente, gabinete y tarjeta de 32 GB.", ROBOTICA, [PROGRAMACION],
     "Programación IV, Redes", 2800, 30000),
    ("Kit de robótica con ESP32", "Dos motores, chasis y driver.", ROBOTICA, [PROGRAMACION, ELECTRONICA],
     "Robótica", 2100, 17000),
]

# (herramienta, cliente, inicio y fin en días desde hoy, estado, días de atraso de la devolución)
ALQUILERES = [
    (0, "cliente1", -20, -18, E.FINALIZADO, 0),
    (1, "cliente2", -15, -13, E.FINALIZADO, 2),  # con recargo, que sale del depósito (RN-07)
    (6, "cliente1", -9, -8, E.FINALIZADO, 0),  # sin calificar: para mostrarlo en la mesa
    (19, "cliente1", -1, 3, E.EN_CURSO, None),
    (10, "cliente2", -6, -2, E.EN_CURSO, None),  # atrasado: al devolverlo se ve el recargo
    (18, "cliente1", 2, 5, E.CONFIRMADO, None),
    (1, "cliente1", 4, 6, E.SOLICITADO, None),
    (1, "cliente2", 5, 8, E.SOLICITADO, None),  # se superpone con la anterior: al confirmar una, la otra se rechaza
    (2, "cliente2", 1, 2, E.SOLICITADO, None),
    (12, "cliente2", 7, 9, E.RECHAZADO, None),
    (15, "cliente1", 10, 12, E.CANCELADO, None),
]

# (alquiler, quién califica, puntaje, comentario)
CALIFICACIONES = [
    (0, "cliente", 5, "Impecable, y me explicó cómo usarlo."),
    (0, "propietario", 5, "Lo devolvió en fecha y como nuevo."),
    (1, "cliente", 4, "Muy buen equipo. Una punta estaba gastada."),
    (1, "propietario", 3, "Lo devolvió dos días tarde, pero avisó."),
]

# Por qué estados pasa un alquiler hasta llegar al suyo (RF-16). El primero y CANCELADO los registra el cliente.
CAMINOS = {
    E.SOLICITADO: [E.SOLICITADO],
    E.RECHAZADO: [E.SOLICITADO, E.RECHAZADO],
    E.CANCELADO: [E.SOLICITADO, E.CANCELADO],
    E.CONFIRMADO: [E.SOLICITADO, E.CONFIRMADO],
    E.EN_CURSO: [E.SOLICITADO, E.CONFIRMADO, E.EN_CURSO],
    E.FINALIZADO: [E.SOLICITADO, E.CONFIRMADO, E.EN_CURSO, E.FINALIZADO],
}


def cargar_demo(session: Session) -> None:
    # Idempotente: si el ADMIN de la demo ya está, no toca nada (tampoco lo que se haya cambiado después).
    if session.exec(select(Usuario).where(Usuario.email == ADMIN)).first() is not None:
        return
    carreras = {c.nombre: c for c in session.exec(select(Carrera)).all()}
    usuarios = crear_usuarios(session, next(iter(carreras.values())).id)
    crear_constancia_de_ejemplo(session, usuarios["pendiente"])
    herramientas = crear_herramientas(session, usuarios, carreras)
    session.flush()  # asigna los ids que necesitan los alquileres
    alquileres = [crear_alquiler(session, usuarios, herramientas, *datos) for datos in ALQUILERES]
    for indice, autor, puntaje, comentario in CALIFICACIONES:
        alquiler = alquileres[indice]
        propietario_id = herramientas[ALQUILERES[indice][0]].propietario_id
        del_cliente = autor == "cliente"
        session.add(Calificacion(
            alquiler_id=alquiler.id,
            autor_id=alquiler.cliente_id if del_cliente else propietario_id,
            calificado_id=propietario_id if del_cliente else alquiler.cliente_id,
            rol_calificado=P.PROPIETARIO if del_cliente else P.CLIENTE,
            puntaje=puntaje,
            comentario=comentario,
        ))
    session.commit()  # todo junto: si algo falla, no queda una demo a medias


def crear_usuarios(session: Session, carrera_id: int) -> dict[str, Usuario]:
    roles = {r.name: r for r in session.exec(select(Role)).all()}
    password_hash = hash_password(PASSWORD)
    usuarios = {}
    for i, (clave, (nombre, apellido, rol, estado)) in enumerate(USUARIOS.items()):
        usuario = Usuario(nombre=nombre, apellido=apellido, email=f"{clave}@example.com", telefono="351 555 0000",
                          carrera_id=carrera_id, legajo=str(40100 + i), password_hash=password_hash, estado=estado)
        usuario.roles = [roles[rol]]
        session.add(usuario)
        usuarios[clave] = usuario
    session.flush()
    return usuarios


def crear_constancia_de_ejemplo(session: Session, usuario: Usuario) -> None:
    # #130: el pendiente tiene una constancia para que el ADMIN la abra en la mesa. Es ficticia y lo dice.
    texto = [
        "CONSTANCIA DE EJEMPLO - FICTICIA",
        "Datos de prueba de Herramientas Ya. No es un documento real.",
        "",
        f"Alumno: {usuario.nombre} {usuario.apellido}",
        f"Legajo: {usuario.legajo}",
        "Condicion: alumno regular",
    ]
    session.add(Constancia(usuario_id=usuario.id, archivo="constancia-de-ejemplo.pdf", tipo="application/pdf",
                           datos=pdf_con_texto(texto)))


def crear_herramientas(
    session: Session, usuarios: dict[str, Usuario], carreras: dict[str, Carrera]
) -> list[Herramienta]:
    # Si una categoría con ese nombre ya existe, se usa esa.
    categorias = {c.nombre: c for c in session.exec(select(Categoria)).all()}
    conservacion = list(Conservacion)
    herramientas = []
    for i, (nombre, descripcion, categoria, usos, materias, precio, deposito) in enumerate(HERRAMIENTAS):
        if categoria not in categorias:
            categorias[categoria] = Categoria(nombre=categoria)
        herramienta = Herramienta(
            nombre=nombre, descripcion=descripcion, materias=materias, precio_dia=Decimal(precio),
            deposito=Decimal(deposito),
            conservacion=conservacion[i % len(conservacion)],
            propietario_id=usuarios["propietario1" if i % 2 == 0 else "propietario2"].id,
            # La última está inactiva: no sale en el catálogo, pero su dueño la ve.
            estado=EstadoHerramienta.INACTIVA if i == len(HERRAMIENTAS) - 1 else EstadoHerramienta.ACTIVA,
        )
        herramienta.categoria = categorias[categoria]
        herramienta.carreras = [carreras[c] for c in usos if c in carreras]
        session.add(herramienta)
        herramientas.append(herramienta)
    return herramientas


def crear_alquiler(
    session: Session, usuarios: dict[str, Usuario], herramientas: list[Herramienta],
    herramienta: int, cliente: str, desde: int, hasta: int, estado: E, atraso: int | None,
) -> Alquiler:
    h, hoy = herramientas[herramienta], fecha_de_hoy()
    inicio, fin = hoy + timedelta(days=desde), hoy + timedelta(days=hasta)
    # Los montos salen de las mismas reglas que usa el sistema (RN-05 y RN-07).
    dias, costo = calcular_costo(inicio, fin, h.precio_dia)
    alquiler = Alquiler(herramienta_id=h.id, cliente_id=usuarios[cliente].id, fecha_inicio=inicio, fecha_fin=fin,
                        dias=dias, precio_dia=h.precio_dia, costo=costo, deposito=h.deposito, estado=estado)
    if atraso is not None:
        alquiler.fecha_devolucion = fin + timedelta(days=atraso)
        r = calcular_recargo(fin, alquiler.fecha_devolucion, h.precio_dia, h.deposito)
        alquiler.dias_atraso, alquiler.recargo = r.dias_atraso, r.recargo
        alquiler.deposito_devuelto, alquiler.deuda = r.deposito_devuelto, r.deuda
    session.add(alquiler)
    session.flush()
    anterior = None
    for paso in CAMINOS[estado]:
        actor = alquiler.cliente_id if paso in (E.SOLICITADO, E.CANCELADO) else h.propietario_id
        session.add(HistorialEstadoAlquiler(alquiler_id=alquiler.id, usuario_id=actor, estado_anterior=anterior,
                                            estado_nuevo=paso))
        anterior = paso
    return alquiler
