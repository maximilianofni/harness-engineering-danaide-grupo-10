"""MDA-4b T1 — Base: usuarios, contraseñas cifradas y primer usuario.

R16. Al arrancar sin usuarios, crear el primer usuario de operaciones de la configuración.
R11, parcial. La contraseña se guarda de forma que no se pueda recuperar.
D4 y D7 de MDA-4b: variables de entorno del primer usuario y de la duración de la sesión.
"""

import pytest
from sqlalchemy import select

from mesa_de_ayuda.app import create_app
from mesa_de_ayuda.config import load_settings
from mesa_de_ayuda.repository import crear_engine, usuarios

ADMIN = "sofia"
CONTRASENA_ADMIN = "contrasena-de-prueba-1"


def _usuarios_guardados(url: str) -> list[dict]:
    with crear_engine(url).connect() as conn:
        return [dict(fila) for fila in conn.execute(select(usuarios)).mappings()]


def test_r16_crea_el_primer_usuario_de_operaciones(base_sqlite_temporal):
    create_app()

    guardados = _usuarios_guardados(base_sqlite_temporal)
    assert [(u["usuario"], u["rol"], u["activo"]) for u in guardados] == [(ADMIN, "operaciones", True)]


def test_r16_no_duplica_el_primer_usuario_al_reiniciar(base_sqlite_temporal):
    create_app()
    create_app()

    assert len(_usuarios_guardados(base_sqlite_temporal)) == 1


def test_r16_con_usuarios_ya_no_necesita_las_variables(base_sqlite_temporal, monkeypatch):
    create_app()
    monkeypatch.delenv("MESA_DE_AYUDA_ADMIN_USUARIO")
    monkeypatch.delenv("MESA_DE_AYUDA_ADMIN_CONTRASENA")

    create_app()

    assert len(_usuarios_guardados(base_sqlite_temporal)) == 1


@pytest.mark.parametrize("variable", ["MESA_DE_AYUDA_ADMIN_USUARIO", "MESA_DE_AYUDA_ADMIN_CONTRASENA"])
def test_r16_sin_usuarios_ni_variables_no_arranca(monkeypatch, variable):
    monkeypatch.delenv(variable)

    with pytest.raises(ValueError, match="MESA_DE_AYUDA_ADMIN"):
        create_app()


def test_r16_contrasena_inicial_corta_no_arranca(monkeypatch):
    monkeypatch.setenv("MESA_DE_AYUDA_ADMIN_CONTRASENA", "corta-11ch!")

    with pytest.raises(ValueError, match="12 caracteres"):
        create_app()


def test_r16_nombre_inicial_invalido_no_arranca(monkeypatch):
    monkeypatch.setenv("MESA_DE_AYUDA_ADMIN_USUARIO", "Sofía López")

    with pytest.raises(ValueError, match="nombre de usuario"):
        create_app()


def test_r11_la_contrasena_se_guarda_cifrada(base_sqlite_temporal):
    create_app()

    guardado = _usuarios_guardados(base_sqlite_temporal)[0]
    assert CONTRASENA_ADMIN not in str(guardado)
    assert guardado["contrasena_cifrada"].startswith("scrypt$")


def test_r11_misma_contrasena_da_cifrados_distintos():
    # D1 de MDA-4b: sal aleatoria por usuario.
    from mesa_de_ayuda.seguridad import cifrar_contrasena, verificar_contrasena

    uno, otro = cifrar_contrasena(CONTRASENA_ADMIN), cifrar_contrasena(CONTRASENA_ADMIN)

    assert uno != otro
    assert verificar_contrasena(CONTRASENA_ADMIN, uno)
    assert verificar_contrasena(CONTRASENA_ADMIN, otro)
    assert not verificar_contrasena("otra-contrasena-1", uno)


def test_config_horas_de_sesion_por_defecto_son_12(monkeypatch):
    monkeypatch.delenv("MESA_DE_AYUDA_HORAS_SESION", raising=False)

    assert load_settings().horas_sesion == 12


def test_config_lee_horas_de_sesion_del_entorno(monkeypatch):
    monkeypatch.setenv("MESA_DE_AYUDA_HORAS_SESION", "10")

    assert load_settings().horas_sesion == 10
