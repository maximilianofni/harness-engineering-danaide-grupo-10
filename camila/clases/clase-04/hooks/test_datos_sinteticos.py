"""Tests del hook datos_sinteticos: un caso que se frena y otro que pasa, por cada tipo de dato.

Correr desde esta carpeta: python -m pytest -q
"""
import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
from datos_sinteticos import decidir  # noqa: E402

HOOK = Path(__file__).parent / "datos_sinteticos.py"


@pytest.mark.parametrize("texto", [
    '"email": "juan.perez@gmail.com"',  # dato de ejemplo
    "Contacto: maria@empresa.com.ar",  # dato de ejemplo
    "DNI 30.123.456",  # dato de ejemplo
    "CUIT: 20-30123456-7",  # dato de ejemplo
    "Teléfono: 11 4567-8901",  # dato de ejemplo
    "+54 9 11 4567 8901",  # dato de ejemplo
    "Tarjeta 4111 1111 1111 1111",  # dato de ejemplo
])
def test_frena_datos_con_pinta_de_reales(texto):
    permiso, motivo = decidir(texto)
    assert permiso == "deny"
    assert motivo


@pytest.mark.parametrize("texto", [
    '"email": "ana.perez@example.com"',
    "laura@mesa.test",
    "noreply@anthropic.com",
    "Ticket T-1004 creado por Ana Pérez",
    "El ticket 12345678 venció",            # un id largo no es un DNI si no dice DNI
    "DNI 30.123.456 (dato de ejemplo)",     # línea marcada como de ejemplo
    "Plazo urgente: 1 h y 4 h",
    "Número de orden 4111 1111 1111 1112",  # no pasa Luhn: no es una tarjeta
])
def test_deja_pasar_datos_sinteticos(texto):
    assert decidir(texto) == ("allow", "")


def correr_hook(evento):
    resultado = subprocess.run([sys.executable, str(HOOK)], input=json.dumps(evento),
                               capture_output=True, text=True, encoding="utf-8")
    return json.loads(resultado.stdout)


def test_evento_de_escritura_con_email_real_se_niega():
    evento = {"tool_name": "Write", "tool_input": {"file_path": "tests/fixtures.py",
                                                   "content": 'CLIENTE = "pedro@hotmail.com"'}}  # dato de ejemplo
    assert correr_hook(evento)["permission"] == "deny"


def test_evento_de_escritura_sintetico_pasa():
    evento = {"tool_name": "Write", "tool_input": {"file_path": "tests/fixtures.py",
                                                   "content": 'CLIENTE = "Ferretería Río"'}}
    assert correr_hook(evento)["permission"] == "allow"


def test_evento_roto_falla_cerrado():
    resultado = subprocess.run([sys.executable, str(HOOK)], input="esto no es json",
                               capture_output=True, text=True, encoding="utf-8")
    assert json.loads(resultado.stdout)["permission"] == "deny"
