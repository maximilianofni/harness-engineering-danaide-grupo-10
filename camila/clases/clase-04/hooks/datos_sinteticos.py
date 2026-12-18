"""Hook preToolUse de Cursor (matcher Write): solo datos sintéticos en el repo.

La constitución dice "Solamente datos sintéticos" (§4), pero hasta ahora era solo una instrucción.
Este hook la hace cumplir: niega la escritura de un archivo que trae datos personales con pinta de
reales: emails de dominios reales, DNI, CUIT o CUIL, teléfonos y números de tarjeta.

Deja pasar:
- emails de dominios reservados para ejemplos (example.com, example.org, example.net, .test,
  .example, .invalid, .localhost) y direcciones noreply;
- líneas marcadas como de ejemplo (contienen "ejemplo", "sintético" o "ficticio").

Recibe el evento como JSON por stdin y responde JSON por stdout, igual que los hooks del kit.
Va con failClosed: true en hooks.json: es un control de protección de datos. Ante un error propio
responde deny y lo explica.

Propuesta de Cami para el grupo (clase 4, parte 2). Para usarlo: copiarlo a .cursor/hooks/ y sumar
a hooks.json, dentro de "preToolUse":
  {"command": "python .cursor/hooks/datos_sinteticos.py", "matcher": "Write", "timeout": 10,
   "failClosed": true}
"""
import json
import re
import sys

DOMINIOS_DE_EJEMPLO = ("example.com", "example.org", "example.net")
TLD_DE_EJEMPLO = (".test", ".example", ".invalid", ".localhost")
MARCA_EJEMPLO = re.compile(r"ejemplo|sint[eé]tic|ficticio", re.I)

EMAIL = re.compile(r"[\w.+-]+@((?:[\w-]+\.)+[a-z]{2,})", re.I)
# DNI, CUIT o CUIL: solo con la palabra cerca, para no confundirlo con un id de ticket.
DOCUMENTO = re.compile(
    r"\b(?:DNI|documento|CUIT|CUIL)\b\D{0,15}(?:\d{2}-?)?\d{1,2}\.?\d{3}\.?\d{3}(?:-?\d)?", re.I)
TELEFONO = re.compile(
    r"\+54[\s-]?9?[\s-]?\d{2,4}[\s-]?\d{3,4}[\s-]?\d{4}"
    r"|\b(?:tel[eé]fono|tel|celular|cel|whatsapp)\b\D{0,10}\d[\d\s-]{7,}\d", re.I)
TARJETA = re.compile(r"\b\d(?:[ -]?\d){12,18}\b")


def luhn(numero):
    digitos = [int(d) for d in re.sub(r"\D", "", numero)]
    total = 0
    for i, d in enumerate(reversed(digitos)):
        if i % 2 == 1:
            d *= 2
            if d > 9:
                d -= 9
        total += d
    return total % 10 == 0


def email_permitido(direccion, dominio):
    dominio = dominio.lower()
    if dominio in DOMINIOS_DE_EJEMPLO or dominio.endswith(TLD_DE_EJEMPLO):
        return True
    return "noreply" in direccion.lower()


def hallazgos(texto):
    """Devuelve la lista de datos con pinta de reales. Separada de main para poder testearla."""
    encontrados = []
    for linea in texto.splitlines():
        if MARCA_EJEMPLO.search(linea):
            continue
        for m in EMAIL.finditer(linea):
            if not email_permitido(m.group(0), m.group(1)):
                encontrados.append(f"un email real ({m.group(1)})")
        if DOCUMENTO.search(linea):
            encontrados.append("un DNI, CUIT o CUIL")
        if TELEFONO.search(linea):
            encontrados.append("un teléfono")
        for m in TARJETA.finditer(linea):
            if luhn(m.group(0)):
                encontrados.append("un número de tarjeta")
    return encontrados


def decidir(texto):
    """Devuelve (permiso, motivo)."""
    datos = hallazgos(texto)
    if datos:
        unicos = list(dict.fromkeys(datos))
        return "deny", ", ".join(unicos)
    return "allow", ""


def textos_del_evento(evento):
    """Junta lo que el agente va a escribir, sin depender del nombre exacto del campo."""
    textos = []

    def recorrer(valor, clave=""):
        if isinstance(valor, dict):
            for k, v in valor.items():
                recorrer(v, k)
        elif isinstance(valor, list):
            for v in valor:
                recorrer(v, clave)
        elif isinstance(valor, str) and clave.lower() in (
                "content", "contents", "text", "new_string", "new_text", "code_edit", "streamcontent"):
            textos.append(valor)

    recorrer(evento.get("tool_input", evento))
    return "\n".join(textos)


def responder(permiso, usuario="", agente=""):
    salida = {"permission": permiso}
    if usuario:
        salida["user_message"] = usuario
    if agente:
        salida["agent_message"] = agente
    print(json.dumps(salida, ensure_ascii=False))
    sys.exit(0)


def main():
    evento = json.loads(sys.stdin.read() or "{}")
    permiso, motivo = decidir(textos_del_evento(evento))
    if permiso == "deny":
        responder("deny", f"Hook datos_sinteticos: frenado (encontré {motivo}).",
                  f"No escribas datos personales reales: encontré {motivo}. Reemplazalos por datos "
                  "inventados (por ejemplo, un email de example.com) o marcá la línea como de ejemplo.")
    responder("allow")


if __name__ == "__main__":
    # Cursor habla con el hook en UTF-8; en Windows la consola usa otra codificación y rompe las tildes.
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    try:
        main()
    except SystemExit:
        raise
    except Exception as error:  # falla cerrado: ante un error propio, no deja pasar
        responder("deny", f"Hook datos_sinteticos: error propio ({error}).",
                  "El hook de datos sintéticos falló; pedile a una persona del equipo que lo revise.")
