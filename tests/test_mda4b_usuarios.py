"""MDA-4b — Gestión de usuarios.

R6. Soporte no gestiona usuarios.
R8. Operaciones da de alta un usuario activo.
R9. Rechazar un nombre de usuario repetido.
R10. Rechazar datos inválidos.
R11. Las contraseñas no se devuelven en ninguna respuesta.
R15. Operaciones consulta los usuarios: nombre, rol y si está activo.
"""

import pytest
from conftest import ADMIN, CONTRASENA_ADMIN, con_sesion

from mesa_de_ayuda.app import create_app

NUEVA = "contrasena-de-lucia"


def _alta(cliente, usuario="lucia", contrasena=NUEVA, rol="soporte"):
    return cliente.post("/usuarios", json={"usuario": usuario, "contrasena": contrasena, "rol": rol})


# T5 — R8 a R11, R15 y R6 (usuarios)


def test_r8_alta_de_usuario_de_soporte(cliente, reloj, reloj_sesiones, reloj_vencimientos):
    response = _alta(cliente)

    assert response.status_code == 201
    assert response.json() == {"usuario": "lucia", "rol": "soporte", "activo": True}
    nueva = con_sesion(create_app(reloj=reloj, reloj_sesiones=reloj_sesiones, reloj_vencimientos=reloj_vencimientos), "lucia", NUEVA)
    assert nueva.get("/tickets").status_code == 200


def test_r8_alta_de_usuario_de_operaciones(cliente):
    response = _alta(cliente, rol="operaciones")

    assert response.json()["rol"] == "operaciones"


def test_r9_nombre_repetido_devuelve_409_sin_cambios(cliente):
    _alta(cliente, rol="soporte")
    antes = cliente.get("/usuarios").json()

    response = _alta(cliente, contrasena="otra-contrasena-9", rol="operaciones")

    assert response.status_code == 409
    assert cliente.get("/usuarios").json() == antes


@pytest.mark.parametrize(
    "datos",
    [
        {"contrasena": NUEVA, "rol": "soporte"},
        {"usuario": "", "contrasena": NUEVA, "rol": "soporte"},
        {"usuario": "Lucia", "contrasena": NUEVA, "rol": "soporte"},
        {"usuario": "lucia perez", "contrasena": NUEVA, "rol": "soporte"},
        {"usuario": "lu", "contrasena": NUEVA, "rol": "soporte"},
        {"usuario": "lucia", "contrasena": "once-chars!", "rol": "soporte"},
        {"usuario": "lucia", "rol": "soporte"},
        {"usuario": "lucia", "contrasena": NUEVA, "rol": "administrador"},
        {"usuario": "lucia", "contrasena": NUEVA},
    ],
)
def test_r10_datos_invalidos_devuelven_422_y_no_crean(cliente, datos):
    antes = cliente.get("/usuarios").json()

    response = cliente.post("/usuarios", json=datos)

    assert response.status_code == 422
    assert cliente.get("/usuarios").json() == antes


def test_r10_contrasena_de_12_caracteres_se_acepta(cliente):
    assert _alta(cliente, contrasena="doce-chars!!").status_code == 201


def test_r11_ninguna_respuesta_contiene_la_contrasena_ni_su_hash(cliente, base_sqlite_temporal):
    from sqlalchemy import select

    from mesa_de_ayuda.repository import crear_engine, usuarios

    respuestas = [
        _alta(cliente),
        cliente.get("/usuarios"),
        cliente.get("/usuarios/lucia"),
        cliente.post("/sesiones", json={"usuario": ADMIN, "contrasena": CONTRASENA_ADMIN}),
    ]
    with crear_engine(base_sqlite_temporal).connect() as conn:
        cifradas = [fila.contrasena_cifrada for fila in conn.execute(select(usuarios))]

    texto = " ".join(response.text for response in respuestas)
    for secreto in [NUEVA, CONTRASENA_ADMIN, "contrasena", *cifradas]:
        assert secreto not in texto


def test_r15_listar_usuarios(cliente):
    _alta(cliente)

    response = cliente.get("/usuarios")

    assert response.status_code == 200
    assert response.json() == [
        {"usuario": "lucia", "rol": "soporte", "activo": True},
        {"usuario": ADMIN, "rol": "operaciones", "activo": True},
    ]


def test_r15_obtener_un_usuario(cliente):
    _alta(cliente)

    assert cliente.get("/usuarios/lucia").json() == {"usuario": "lucia", "rol": "soporte", "activo": True}


def test_r15_obtener_usuario_inexistente_devuelve_404(cliente):
    assert cliente.get("/usuarios/nadie").status_code == 404


def test_r6_soporte_no_gestiona_usuarios_403(cliente_soporte):
    respuestas = [
        cliente_soporte.get("/usuarios"),
        cliente_soporte.get(f"/usuarios/{ADMIN}"),
        _alta(cliente_soporte),
    ]

    assert [response.status_code for response in respuestas] == [403, 403, 403]


# T6 — R4, R12, R13, R14 y R2 (usuario desactivado)


def _desactivar(cliente, usuario):
    return cliente.post(f"/usuarios/{usuario}/desactivacion")


def test_r12_desactivar_conserva_el_usuario_desactivado(cliente):
    _alta(cliente)

    response = _desactivar(cliente, "lucia")

    assert response.status_code == 200
    assert response.json() == {"usuario": "lucia", "rol": "soporte", "activo": False}
    assert {"usuario": "lucia", "rol": "soporte", "activo": False} in cliente.get("/usuarios").json()


def test_r2_usuario_desactivado_no_inicia_sesion(cliente):
    _alta(cliente)
    _desactivar(cliente, "lucia")
    incorrecta = cliente.post("/sesiones", json={"usuario": "lucia", "contrasena": "otra-contrasena-1"})

    response = cliente.post("/sesiones", json={"usuario": "lucia", "contrasena": NUEVA})

    assert response.status_code == 401
    assert response.json() == incorrecta.json()


def test_r4_sesion_abierta_de_usuario_desactivado_devuelve_401(cliente, reloj, reloj_sesiones, reloj_vencimientos):
    _alta(cliente)
    de_lucia = con_sesion(create_app(reloj=reloj, reloj_sesiones=reloj_sesiones, reloj_vencimientos=reloj_vencimientos), "lucia", NUEVA)
    assert de_lucia.get("/tickets").status_code == 200

    _desactivar(cliente, "lucia")

    assert de_lucia.get("/tickets").status_code == 401
    assert de_lucia.post("/tickets", json={"titulo": "No debería", "prioridad": "alta"}).status_code == 401
    assert cliente.get("/tickets").json() == []


def test_r13_no_desactiva_al_ultimo_de_operaciones_409(cliente):
    _alta(cliente, rol="soporte")

    response = _desactivar(cliente, ADMIN)

    assert response.status_code == 409
    assert cliente.get(f"/usuarios/{ADMIN}").json()["activo"] is True


def test_r13_desactiva_un_operaciones_si_queda_otro(cliente):
    _alta(cliente, rol="operaciones")

    response = _desactivar(cliente, ADMIN)

    assert response.status_code == 200
    assert response.json()["activo"] is False


def test_r13_un_operaciones_desactivado_no_cuenta_como_activo(cliente, reloj, reloj_sesiones):
    _alta(cliente, rol="operaciones")
    _desactivar(cliente, "lucia")

    assert _desactivar(cliente, ADMIN).status_code == 409


def test_r12_desactivar_usuario_ya_desactivado_devuelve_409(cliente):
    _alta(cliente)
    _desactivar(cliente, "lucia")

    assert _desactivar(cliente, "lucia").status_code == 409


def test_r12_desactivar_usuario_inexistente_devuelve_404(cliente):
    assert _desactivar(cliente, "nadie").status_code == 404


def test_r12_soporte_no_desactiva_usuarios_403(cliente, cliente_soporte):
    _alta(cliente)

    assert _desactivar(cliente_soporte, "lucia").status_code == 403
    assert cliente.get("/usuarios/lucia").json()["activo"] is True


def test_r14_borrar_usuario_devuelve_405_y_lo_conserva(cliente):
    _alta(cliente)

    response = cliente.delete("/usuarios/lucia")

    assert response.status_code == 405
    assert cliente.get("/usuarios/lucia").status_code == 200
