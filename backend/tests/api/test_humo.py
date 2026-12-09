from decimal import Decimal

from model import permisos as P
from tests.conftest import PASSWORD
from utils.fechas import fecha_de_hoy


# Test de humo (regla 5 de «Cómo trabajamos»): recorre el flujo principal como un usuario.
# Se corre antes de cada pull request. Si falla y los tests de la tarjeta pasan, el problema
# es la integración con lo que ya estaba en main. Cada tarjeta que agrega un paso lo suma al final.
def test_flujo_principal(client, seed, admin, propietario, cliente):
    # 1. Registro de un propietario y de un cliente (#12).
    personas = {
        P.PROPIETARIO: "humo.prop@email.com",
        P.CLIENTE: "humo.cliente@email.com",
    }
    carrera_id = client.get("/carreras").json()[0]["id"]  # #10
    for rol, email in personas.items():
        datos = {"nombre": "Humo", "apellido": rol.title(), "email": email, "password": PASSWORD,
                 "telefono": "1100000000", "carrera_id": carrera_id, "legajo": "999", "roles": [rol]}
        constancia = {"constancia": ("constancia.pdf", b"%PDF-1.4 humo", "application/pdf")}  # #130
        registro = client.post("/auth/register", data=datos, files=constancia)
        assert registro.status_code == 201, registro.text

    # 2. Login de los dos (#11).
    headers = {}
    for rol, email in personas.items():
        login = client.post("/auth/login", json={"email": email, "password": PASSWORD})
        assert login.status_code == 200, login.text
        headers[rol] = {"Authorization": f"Bearer {login.json()['token']}"}

    # 3. Cada token recupera la sesión de su usuario (#13).
    for rol, email in personas.items():
        perfil = client.get("/me", headers=headers[rol])
        assert perfil.status_code == 200, perfil.text
        assert perfil.json()["email"] == email
        assert perfil.json()["roles"] == [rol]

    # 4. Publicar una herramienta (#19). Los usuarios registrados quedan PENDIENTE
    # hasta que exista la validación (#39), así que publica el propietario validado del seed.
    categoria = client.post("/categorias", json={"nombre": "Eléctricas"}, headers=admin)
    assert categoria.status_code == 201, categoria.text
    carrera_id = client.get("/carreras").json()[0]["id"]
    publicada = client.post(
        "/herramientas",
        json={
            "nombre": "Taladro",
            "descripcion": "Taladro de 750 W",
            "conservacion": "BUENA",
            "precio_dia": "1500.00",
            "deposito": "3000.00",
            "categoria_id": categoria.json()["id"],
            "carreras": [carrera_id],
        },
        headers=propietario,
    )
    assert publicada.status_code == 201, publicada.text

    hoy = str(fecha_de_hoy())
    solicitud = client.post("/alquileres", headers=cliente, json={
        "herramienta_id": publicada.json()["id"], "fecha_inicio": hoy, "fecha_fin": hoy})
    assert solicitud.status_code == 201, solicitud.text

    ruta = f"/alquileres/{solicitud.json()['id']}"
    for accion in ("confirmar", "entregar"):
        assert client.post(f"{ruta}/{accion}", headers=propietario).status_code == 204
    devolucion = client.post(f"{ruta}/devolver", headers=propietario)
    assert devolucion.status_code == 200
    assert devolucion.json()["dias_atraso"] == 0
    assert client.get(ruta, headers=cliente).json()["estado"] == "FINALIZADO"

    # Cada parte califica a la otra, y la reputación queda a la vista (#28).
    for headers_parte in (cliente, propietario):
        assert client.post(f"{ruta}/calificaciones", headers=headers_parte, json={"puntaje": 5}).status_code == 201
    propietario_id = client.get("/me", headers=propietario).json()["id"]
    reputacion = client.get(f"/usuarios/{propietario_id}/reputacion")
    assert reputacion.json()["como_propietario"] == {"promedio": 5.0, "cantidad": 1}

    # El alquiler terminado queda en el historial de las dos partes (#35).
    for headers_parte, como in ((propietario, "propietario"), (cliente, "cliente")):
        historial = client.get("/me/historial", headers=headers_parte, params={"como": como}).json()
        assert (historial["cantidad"], Decimal(historial["total"])) == (1, 1500)
