"""Cifrado de contraseñas y tokens de sesión (D1 y D2 de MDA-4b).

Solo biblioteca estándar: sin dependencias nuevas.
"""

import hashlib
import hmac
import secrets

# Parámetros de scrypt recomendados para contraseñas interactivas.
_N, _R, _P = 2**14, 8, 1


def cifrar_contrasena(contrasena: str) -> str:
    # Sal aleatoria por contraseña: dos usuarios con la misma contraseña no comparten cifrado.
    sal = secrets.token_bytes(16)
    return f"scrypt${sal.hex()}${_scrypt(contrasena, sal).hex()}"


def verificar_contrasena(contrasena: str, cifrada: str) -> bool:
    _, sal, esperado = cifrada.split("$")
    # Comparación de tiempo constante.
    return hmac.compare_digest(_scrypt(contrasena, bytes.fromhex(sal)).hex(), esperado)


def nuevo_token() -> str:
    return secrets.token_urlsafe(32)


def hash_de_token(token: str) -> str:
    # En la base se guarda solo el hash: quien lea la base no obtiene tokens usables (D2).
    return hashlib.sha256(token.encode()).hexdigest()


def _scrypt(contrasena: str, sal: bytes) -> bytes:
    return hashlib.scrypt(contrasena.encode(), salt=sal, n=_N, r=_R, p=_P)
