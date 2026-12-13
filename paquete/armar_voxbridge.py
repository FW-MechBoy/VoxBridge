"""Arma la carpeta del instalador de VoxBridge y el zip para pasar a los compañeros.

Usar después de compilar VoxBridge.spec (queda en dist/VoxBridge) e "Instalar VoxBridge.spec" (queda en inst_dist).
    python armar_voxbridge.py          arma la carpeta Instalador
    python armar_voxbridge.py --zip    además arma "Instalar VoxBridge.zip"
"""
import os
import shutil
import sys
import time
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
INST = AQUI / "Instalador"
CONT = INST / "contenido"
LEEME = AQUI / "LEEME - Cómo usar VoxBridge.txt"

# programa: se reemplazan el .exe y _internal; los modelos (datos) quedan como están.
# Solo si hay una compilación nueva en dist: si ya se movió, la carpeta queda como está (se puede correr dos veces).
NUEVO = AQUI / "dist" / "VoxBridge" / "VoxBridge.exe"
if not NUEVO.exists() and not (CONT / "VoxBridge.exe").exists():
    sys.exit("Falta el programa: compilá VoxBridge.spec primero.")
for viejo in (() if not NUEVO.exists() else  ("TraductorReuniones.exe", "AlToque.exe", "VoxBridge.exe", "_internal", "LEEME - Cómo usar el traductor.txt",
              "LEEME - Cómo usar Al Toque.txt")):
    p = CONT / viejo
    if p.is_dir():
        shutil.rmtree(p)
    elif p.exists():
        p.unlink()
if NUEVO.exists():
    shutil.move(str(NUEVO), CONT / "VoxBridge.exe")
    shutil.move(str(AQUI / "dist" / "VoxBridge" / "_internal"), CONT / "_internal")
shutil.copy2(LEEME, CONT / LEEME.name)

# idiomas: todos los paquetes de traducción instalados y la voz alemana (Piper)
ARGOS = Path.home() / ".local" / "share" / "argos-translate" / "packages"
for paq in ARGOS.iterdir():
    if paq.is_dir() and not (CONT / "datos" / "argos" / paq.name).exists():
        shutil.copytree(paq, CONT / "datos" / "argos" / paq.name)
(CONT / "datos" / "voces").mkdir(parents=True, exist_ok=True)
for f in (Path.home() / ".traductor-local" / "voces").glob("de_DE-thorsten-high.onnx*"):
    shutil.copy2(f, CONT / "datos" / "voces" / f.name)
print("idiomas:", sorted(p.name for p in (CONT / "datos" / "argos").iterdir()))

# instalador
for viejo in ("Instalar Traductor de Reuniones.exe", "Instalar Al Toque.exe", "LEEME - Cómo usar el traductor.txt",
              "LEEME - Cómo usar Al Toque.txt"):
    (INST / viejo).unlink(missing_ok=True)
shutil.copy2(AQUI / "inst_dist" / "Instalar VoxBridge.exe", INST / "Instalar VoxBridge.exe")
shutil.copy2(LEEME, INST / LEEME.name)
print("carpeta lista:", sorted(p.name for p in INST.iterdir()))
print("contenido:", sorted(p.name for p in CONT.iterdir()))

if "--zip" in sys.argv:
    t = time.time()
    destino = AQUI / "Instalar VoxBridge.zip"
    with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
        for d, _, fs in os.walk(INST):
            for f in fs:
                p = Path(d) / f
                nombre = Path("VoxBridge") / p.relative_to(INST)
                z.write(p, str(nombre), compress_type=zipfile.ZIP_STORED if f.endswith((".bin", ".onnx", ".dll", ".exe"))
                        else zipfile.ZIP_DEFLATED)
    print("zip listo en", round(time.time() - t), "s")
    with zipfile.ZipFile(destino) as z:
        print("verificado:", z.testzip() is None, len(z.namelist()), "archivos,", round(destino.stat().st_size / 2**30, 2), "GB")
