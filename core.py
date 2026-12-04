"""
El núcleo de AMBER: conversa con su cerebro (IA local) y usa las herramientas.

Cómo funciona una respuesta:
  1. Le mandamos al modelo toda la conversación + la personalidad + las herramientas.
  2. El modelo contesta. Puede:
     a) Responder con texto → se lo enseñamos a la usuaria. Fin.
     b) Pedir usar herramientas ("tool_calls") → las ejecutamos aquí,
        le mandamos los resultados y volvemos al paso 1.
  Ese ir y venir es el "bucle del agente".
"""

from cerebro import pensar
from personality import instrucciones
from tools import TOOLS_OLLAMA, ejecutar

MAX_VUELTAS = 6   # máximo de idas y venidas con herramientas en una misma respuesta


class Amber:
    def __init__(self):
        # La personalidad y lo que sabe de ti van como primer mensaje ("system")
        self.historial = [{"role": "system", "content": instrucciones()}]

    def preguntar(self, texto: str) -> str:
        self.historial.append({"role": "user", "content": texto})

        for _ in range(MAX_VUELTAS):
            mensaje = pensar(self.historial, TOOLS_OLLAMA)
            llamadas = mensaje.get("tool_calls") or []

            # Guardamos la respuesta tal cual: el modelo necesita ver después
            # qué herramientas pidió y con qué datos.
            self.historial.append({
                "role": "assistant",
                "content": mensaje.get("content", ""),
                **({"tool_calls": llamadas} if llamadas else {}),
            })

            if not llamadas:
                return (mensaje.get("content") or "").strip() or "(sin respuesta)"

            # El modelo quiere usar herramientas: las ejecutamos y le devolvemos
            # cada resultado como un mensaje "tool".
            for llamada in llamadas:
                funcion = llamada.get("function", {})
                nombre = funcion.get("name", "")
                resultado, error = ejecutar(nombre, funcion.get("arguments") or {})
                self.historial.append({
                    "role": "tool",
                    "tool_name": nombre,
                    "content": ("ERROR: " if error else "") + resultado,
                })

        return "Me he liado dando vueltas con las herramientas. ¿Me lo repites de otra forma?"
