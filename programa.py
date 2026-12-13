"""Arranque de VoxBridge, el traductor de reuniones portable (versión para compañeros, sin voz clonada).

Todo lo que necesita viene en la carpeta "datos" junto al .exe: no descarga nada ni usa internet.
"""
import os
import sys
import types
from pathlib import Path

CARPETA = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
DATOS = CARPETA / "datos"

os.environ.setdefault("TRADUCTOR_SIN_CLON", "1")
os.environ.setdefault("TRADUCTOR_MODELOS", str(DATOS))
os.environ.setdefault("TRADUCTOR_WHISPER", str(DATOS / "whisper"))
os.environ.setdefault("TRADUCTOR_BASE", str(Path(os.getenv("APPDATA", Path.home())) / "VoxBridge"))
# traducción: paquetes incluidos, separador de oraciones liviano y nada de internet
os.environ.setdefault("XDG_DATA_HOME", str(DATOS / "argos-data"))
os.environ.setdefault("ARGOS_PACKAGES_DIR", str(DATOS / "argos"))
os.environ.setdefault("ARGOS_CHUNK_TYPE", "MINISBD")
os.environ.setdefault("ARGOS_STANZA_AVAILABLE", "0")
os.environ["HF_HUB_OFFLINE"] = "1"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

# argostranslate importa "stanza" (que arrastra torch, >1 GB) aunque no lo usemos: lo reemplazamos por un módulo vacío
if "stanza" not in sys.modules:
    sys.modules["stanza"] = types.ModuleType("stanza")
    sys.modules["stanza"].Pipeline = None

Path(os.environ["TRADUCTOR_BASE"]).mkdir(parents=True, exist_ok=True)

# sin consola (programa con ventana) no hay dónde imprimir: lo mandamos a un archivo de registro
if sys.stdout is None or sys.stderr is None:
    _log = open(Path(os.environ["TRADUCTOR_BASE"]) / "registro.txt", "w", encoding="utf-8", buffering=1)
    sys.stdout = sys.stdout or _log
    sys.stderr = sys.stderr or _log

import app  # noqa: E402

def _autoprueba(a):
    """VoxBridge.exe --autoprueba : carga todo, traduce, genera voz, escribe el resultado y se cierra."""
    def esperar():
        if a.motores is None:
            a.after(500, esperar)
            return
        try:
            t = a.motores["trad"]
            print("AUTOPRUEBA es->en:", t.traducir("Buenos días, empecemos la reunión.", "es", "en"), flush=True)
            print("AUTOPRUEBA en->es:", t.traducir("Can you share your screen, please?", "en", "es"), flush=True)
            print("AUTOPRUEBA voz:", len(a.motores["en"].sintetizar("Testing.")) > 1000, flush=True)
            for L in ("fr", "pt", "de", "zh", "ja", "hi"):
                frase = t.traducir("Buenos días, empecemos la reunión.", "es", L)
                vuelta = t.traducir(frase, L, "es")
                voz = len(a.motor_voz(L).sintetizar(frase)) > 1000
                print(f"AUTOPRUEBA {L}: {frase} | vuelta: {vuelta} | voz: {voz}", flush=True)
            print("AUTOPRUEBA oido:", a.motores["asr"].device, flush=True)
            print("AUTOPRUEBA OK", flush=True)
        except Exception as e:  # noqa: BLE001
            print("AUTOPRUEBA ERROR:", repr(e), flush=True)
        a.after(100, a.cerrar)
    a.after(500, esperar)


if __name__ == "__main__":
    ventana = app.App()
    if "--autoprueba" in sys.argv:
        ventana.withdraw()  # la prueba corre sin mostrar la ventana
        _autoprueba(ventana)
    ventana.mainloop()
