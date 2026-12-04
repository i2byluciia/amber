"""
Arranque de AMBER en la terminal:  .venv/bin/python main.py
Para salir: escribe "salir" (o "exit"), o pulsa Ctrl+D.
"""

from dotenv import load_dotenv

load_dotenv()   # lee el archivo .env (modelo, dirección de Ollama) ANTES de importar el cerebro

from cerebro import MODELO, URL, CerebroNoDisponible  # noqa: E402
from core import Amber  # noqa: E402
from memory import init_database  # noqa: E402

LAVANDA = "\033[38;2;167;157;218m"
GRIS = "\033[38;2;140;140;140m"
NORMAL = "\033[0m"


def main():
    init_database()
    amber = Amber()
    print(f"{LAVANDA}AMBER{NORMAL} {GRIS}está despierta ({MODELO} en {URL}). "
          f"Escribe \"salir\" para terminar.{NORMAL}\n")

    while True:
        try:
            texto = input("Tú: ").strip()
        except (EOFError, KeyboardInterrupt):
            print(f"\n{LAVANDA}AMBER:{NORMAL} ¡Hasta luego!")
            break

        if not texto:
            continue
        if texto.lower() in ("salir", "exit", "adiós", "adios"):
            print(f"{LAVANDA}AMBER:{NORMAL} ¡Hasta luego!")
            break

        print(f"{GRIS}pensando...{NORMAL}", end="\r", flush=True)
        try:
            respuesta = amber.preguntar(texto)
        except CerebroNoDisponible as error:
            respuesta = f"No puedo pensar ahora mismo: {error}"
        print(" " * 20, end="\r")   # borra el "pensando..."

        print(f"{LAVANDA}AMBER:{NORMAL} {respuesta}\n")


if __name__ == "__main__":
    main()
