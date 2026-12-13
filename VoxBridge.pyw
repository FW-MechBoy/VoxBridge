"""Abre TU VoxBridge (con tu voz), sin ventana negra. Lo usa el ícono del escritorio."""
import os
import runpy
import sys
import warnings

CARPETA = os.path.dirname(os.path.abspath(__file__))
os.chdir(CARPETA)
sys.path.insert(0, CARPETA)
base = os.path.join(os.path.expanduser("~"), ".traductor-local")
os.makedirs(base, exist_ok=True)
sys.stdout = sys.stderr = open(os.path.join(base, "registro.txt"), "w", encoding="utf-8", buffering=1)
warnings.filterwarnings("ignore")
runpy.run_path(os.path.join(CARPETA, "app.py"), run_name="__main__")
