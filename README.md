# AMBER 🧡

AMBER es un asistente personal inteligente diseñado para aprender, recordar y ayudar en el día a día.

El proyecto busca integrar **IA, automatización, voz, memoria, domótica y un homelab** en un único ecosistema personal.

AMBER crecerá progresivamente, empezando por un núcleo de IA y evolucionando hacia un asistente capaz de interactuar con servicios, dispositivos y el entorno del usuario.

> **AMBER — A personal AI assistant, built from scratch.**

---

## 🏠 100 % local

AMBER no depende de ninguna IA de pago: piensa con un modelo **local** servido por
[Ollama](https://ollama.com). Hoy corre en el portátil (para desarrollar); su casa
definitiva será el **homelab**, y para mudarla basta con cambiar una línea del `.env`.

## 🚀 Cómo arrancarla

```bash
# 1. El cerebro (una sola vez)
sudo pacman -S ollama && sudo systemctl enable --now ollama
ollama pull qwen2.5:3b

# 2. AMBER
python -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env        # opcional: modelo y dirección de Ollama
.venv/bin/python main.py
```

## 🧩 Cómo está hecha

| Archivo | Qué hace |
|---|---|
| `main.py` | La conversación en la terminal |
| `core.py` | El núcleo: conversa con el cerebro y usa las herramientas (bucle del agente) |
| `cerebro.py` | La conexión con la IA local (Ollama), esté en el portátil o en el homelab |
| `personality.py` | Su personalidad y lo que sabe de ti al empezar |
| `tools.py` | Lo que puede **hacer** (memoria, fecha y hora…) |
| `memory.py` | La memoria (SQLite): recuerdos, preferencias, proyectos |

## 🗺️ Fases

1. ✅ **Núcleo**: conversar escribiendo, con personalidad y memoria, con IA local
2. ⬜ **Manos**: controlar el escritorio (música, volumen, apps, notificaciones…)
3. ⬜ **Ventanita** en el escritorio con un atajo de teclado
4. ⬜ **Voz**: palabra de activación, escuchar y hablar (también local)
5. ⬜ **Móvil** y otros dispositivos
6. ⬜ **Homelab**: mudarla a su casa definitiva con un modelo grande
7. ⬜ **Extras**: recordatorios, calendario, domótica, QLC+…
