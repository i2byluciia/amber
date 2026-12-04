"""
Herramientas de AMBER: lo que puede HACER, no solo decir.

Cada herramienta tiene dos partes:
  1. Su descripción (en TOOLS): le explica a la IA qué hace y qué datos necesita.
     La IA lee esto para decidir CUÁNDO usarla.
  2. Su función de Python: lo que pasa de verdad cuando la IA la usa.

Para añadir una herramienta nueva: escribe la función, añade su descripción a
TOOLS y regístrala en FUNCIONES. Nada más.
"""

import json
import locale
from datetime import datetime

from memory import (
    get_preference,
    list_preferences,
    recall_persistent,
    remember_persistent,
    set_preference,
)


# ---------- Las funciones (lo que pasa de verdad) ----------

def guardar_recuerdo(contenido: str, importancia: int) -> str:
    importancia = max(1, min(10, int(importancia)))
    remember_persistent(contenido.strip(), importancia)
    return f"Guardado (importancia {importancia})."


def consultar_recuerdos() -> str:
    recuerdos = recall_persistent()
    if not recuerdos:
        return "No hay recuerdos guardados todavía."
    return "\n".join(
        f"- {contenido} (importancia {importancia}, desde {creado[:10]})"
        for _id, contenido, importancia, creado, _actualizado in recuerdos
    )


def guardar_preferencia(clave: str, valor: str) -> str:
    clave = clave.strip().lower()
    anterior = get_preference(clave)
    set_preference(clave, valor.strip())
    if anterior and anterior != valor.strip():
        return f"Actualizada: «{clave}» era «{anterior}», ahora es «{valor.strip()}»."
    return f"Guardada: «{clave}» = «{valor.strip()}»."


def consultar_preferencias() -> str:
    preferencias = list_preferences()
    if not preferencias:
        return "No hay preferencias guardadas todavía."
    return "\n".join(f"- {clave}: {valor}" for clave, valor in preferencias)


def fecha_y_hora() -> str:
    try:
        locale.setlocale(locale.LC_TIME, "")   # fecha en el idioma del sistema (español)
    except locale.Error:
        pass
    return datetime.now().strftime("%A %d de %B de %Y, %H:%M")


# ---------- Las descripciones (lo que lee la IA) ----------

TOOLS = [
    {
        "name": "guardar_recuerdo",
        "description": (
            "Guarda en la memoria permanente algo que la usuaria ha contado y que "
            "conviene recordar en el futuro: datos sobre su vida, proyectos, gustos "
            "generales, personas importantes, planes. No lo uses para cosas triviales "
            "o pasajeras de la conversación."
        ),
        "parametros": {
            "type": "object",
            "properties": {
                "contenido": {
                    "type": "string",
                    "description": "El recuerdo, redactado en una frase clara y autónoma.",
                },
                "importancia": {
                    "type": "integer",
                    "description": "De 1 (curiosidad) a 10 (fundamental para conocerla).",
                },
            },
            "required": ["contenido", "importancia"],
            "additionalProperties": False,
        },
    },
    {
        "name": "consultar_recuerdos",
        "description": (
            "Devuelve todos los recuerdos guardados, de más a menos importante. "
            "Úsala cuando necesites algo que la usuaria te contó en otra conversación."
        ),
        "parametros": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
    {
        "name": "guardar_preferencia",
        "description": (
            "Guarda o actualiza una preferencia concreta de la usuaria en forma "
            "clave → valor (por ejemplo 'color favorito' → 'lavanda', "
            "'música para concentrarse' → 'lo-fi'). Si la clave ya existía, se sustituye."
        ),
        "parametros": {
            "type": "object",
            "properties": {
                "clave": {"type": "string", "description": "Nombre corto de la preferencia, en minúsculas."},
                "valor": {"type": "string", "description": "El valor de la preferencia."},
            },
            "required": ["clave", "valor"],
            "additionalProperties": False,
        },
    },
    {
        "name": "consultar_preferencias",
        "description": "Devuelve todas las preferencias guardadas de la usuaria.",
        "parametros": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
    {
        "name": "fecha_y_hora",
        "description": "Devuelve la fecha y la hora actuales del ordenador de la usuaria.",
        "parametros": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
]

# Formato que entiende Ollama (el mismo que usan casi todas las IAs locales)
TOOLS_OLLAMA = [
    {
        "type": "function",
        "function": {
            "name": t["name"],
            "description": t["description"],
            "parameters": t["parametros"],
        },
    }
    for t in TOOLS
]

FUNCIONES = {
    "guardar_recuerdo": guardar_recuerdo,
    "consultar_recuerdos": consultar_recuerdos,
    "guardar_preferencia": guardar_preferencia,
    "consultar_preferencias": consultar_preferencias,
    "fecha_y_hora": fecha_y_hora,
}


def ejecutar(nombre: str, datos) -> tuple[str, bool]:
    """Ejecuta la herramienta que pide la IA. Devuelve (resultado, hubo_error)."""
    funcion = FUNCIONES.get(nombre)
    if funcion is None:
        return f"No existe ninguna herramienta llamada «{nombre}».", True
    if isinstance(datos, str):            # por si llegan como texto JSON
        datos = json.loads(datos)
    try:
        return funcion(**(datos or {})), False
    except Exception as error:            # el error se le cuenta a la IA, no rompe Amber
        return f"Error al ejecutar «{nombre}»: {error}", True
