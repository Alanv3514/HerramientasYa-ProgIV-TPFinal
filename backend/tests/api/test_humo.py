from model import permisos as P
from tests.conftest import PASSWORD


# Test de humo (regla 5 de «Cómo trabajamos»): recorre el flujo principal como un usuario.
# Se corre antes de cada pull request. Si falla y los tests de la tarjeta pasan, el problema
# es la integración con lo que ya estaba en main. Cada tarjeta que agrega un paso lo suma al final.
def test_flujo_principal(client, seed, admin, propietario):
    # 1. Registro de un propietario y de un cliente (#12).
    personas = {
        P.PROPIETARIO: "humo.prop@email.com",
        P.CLIENTE: "humo.cliente@email.com",
    }
    carrera_id = client.get("/carreras").json()[0]["id"]  # #10
    for rol, email in personas.items():
        datos = {"nombre": "Humo", "apellido": rol.title(), "email": email, "password": PASSWORD,
                 "telefono": "1100000000", "carrera_id": carrera_id, "legajo": "999", "roles": [rol]}
        registro = client.post("/auth/register", json=datos)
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

    # Pasos que faltan, en orden (cada tarjeta suma el suyo):
    # buscarla en el catálogo (#20)
    # · solicitar el alquiler (#23) · confirmar, entregar y devolver (#24, #25)
    # · calificar (#28) · ver el historial (#35).
    # Los usuarios registrados quedan PENDIENTE: para operar, el ADMIN los valida (#39).
