"""
Conexión con el "cerebro" de AMBER: un modelo de IA local servido por Ollama.

Ollama es un pequeño servidor que ejecuta modelos de IA en tu propia máquina.
AMBER le habla por la red (HTTP), así que da igual dónde esté:
  - hoy:          en el portátil      → http://localhost:11434
  - en el futuro: en el homelab       → http://<ip-del-homelab>:11434
Solo hay que cambiar AMBER_OLLAMA_URL en el archivo .env.

Sin librerías extra: solo la biblioteca estándar de Python (urllib + json).
"""

import json
import os
import urllib.error
import urllib.request

URL = os.getenv("AMBER_OLLAMA_URL", "http://localhost:11434").rstrip("/")
MODELO = os.getenv("AMBER_MODEL", "qwen2.5:3b")
ESPERA_MAXIMA = 300   # segundos: en un portátil sin gráfica un modelo puede tardar


class CerebroNoDisponible(Exception):
    """Ollama no está encendido, no se puede alcanzar o falta el modelo."""


def pensar(mensajes: list, herramientas: list) -> dict:
    """
    Manda la conversación al modelo y devuelve su mensaje de respuesta:
      {"role": "assistant", "content": "texto...", "tool_calls": [...]}
    "tool_calls" solo aparece si el modelo quiere usar herramientas.
    """
    peticion = {
        "model": MODELO,
        "messages": mensajes,
        "tools": herramientas,
        "stream": False,          # esperamos la respuesta entera
        "keep_alive": "5m",       # deja el modelo cargado 5 min (en el portátil, la RAM es justa)
    }
    datos = json.dumps(peticion).encode("utf-8")
    req = urllib.request.Request(
        f"{URL}/api/chat", data=datos, headers={"Content-Type": "application/json"}
    )

    try:
        with urllib.request.urlopen(req, timeout=ESPERA_MAXIMA) as respuesta:
            return json.load(respuesta)["message"]
    except urllib.error.HTTPError as error:
        detalle = error.read().decode("utf-8", "replace")
        if error.code == 404:
            raise CerebroNoDisponible(
                f"El modelo «{MODELO}» no está descargado. Ejecuta: ollama pull {MODELO}"
            ) from error
        raise CerebroNoDisponible(f"Ollama ha devuelto un error {error.code}: {detalle}") from error
    except (urllib.error.URLError, ConnectionError, TimeoutError) as error:
        raise CerebroNoDisponible(
            f"No encuentro a Ollama en {URL}. ¿Está encendido? (systemctl status ollama)"
        ) from error
