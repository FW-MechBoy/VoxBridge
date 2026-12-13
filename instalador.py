"""Instalador (y desinstalador) de VoxBridge, el traductor de reuniones.

Estructura esperada junto a este .exe:
    contenido\\                 el programa (VoxBridge.exe, _internal\\, datos\\, LEEME)
    VBCABLE_Driver_Pack46\\     paquete oficial de VB-CABLE, sin modificar (www.vb-cable.com)

Instala en la carpeta del usuario (no pide permisos de administrador, salvo para VB-CABLE).
Uso para pruebas: --auto <carpeta> [--sin-accesos-en <carpeta>]   ·   --desinstalar [--auto]
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import winreg
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

APP = "VoxBridge"
CLAVE = "VoxBridge"
VERSION = "1.0"
EXE = "VoxBridge.exe"
AQUI = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).resolve().parent
ORIGEN = AQUI / "contenido"
VBCABLE = next(AQUI.glob("VBCABLE_Driver_Pack*"), None)
DESTINO = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "Programs" / CLAVE
ESCRITORIO = Path(os.environ.get("USERPROFILE", Path.home())) / "Desktop"
MENU = Path(os.environ.get("APPDATA", Path.home())) / "Microsoft" / "Windows" / "Start Menu" / "Programs"
REG = rf"Software\Microsoft\Windows\CurrentVersion\Uninstall\{CLAVE}"
SIN_VENTANA = 0x08000000
FONDO, PANEL, CAMPO, LINEA = "#0d0b0a", "#171210", "#211a17", "#30261f"
TEXTO, SUAVE, ORO, BRASA, BRASA2, OK = "#f4ede5", "#bcae9f", "#e6bd6e", "#ff6a3d", "#d63c1c", "#3ccf7c"
ICONO = Path(getattr(sys, "_MEIPASS", AQUI)) / "icono.ico"


# ---------------------------------------------------------------- piezas
def avisar(*a) -> None:
    if sys.stdout is not None:
        print(*a, flush=True)


def powershell(cmd: str) -> str:
    r = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
                       capture_output=True, text=True, creationflags=SIN_VENTANA)
    return r.stdout.strip()


def vbcable_instalado() -> bool:
    out = powershell("(Get-CimInstance Win32_SoundDevice | Where-Object { $_.Name -like '*VB-Audio Virtual Cable*' }"
                     " | Measure-Object).Count")
    return out.isdigit() and int(out) > 0


def instalar_vbcable() -> bool:
    """Abre el instalador oficial de VB-CABLE como administrador (Windows pide confirmación) y espera."""
    setup = VBCABLE / "VBCABLE_Setup_x64.exe"
    ruta = str(setup).replace("'", "''")
    carpeta = str(VBCABLE).replace("'", "''")
    out = powershell(f"try {{ $p = Start-Process -FilePath '{ruta}' -WorkingDirectory '{carpeta}' -Verb RunAs "
                     f"-PassThru -Wait; 'OK' }} catch {{ 'CANCELADO' }}")
    return out.endswith("OK")


def acceso_directo(lnk: Path, destino: Path, carpeta: Path) -> None:
    lnk.parent.mkdir(parents=True, exist_ok=True)
    q = lambda p: str(p).replace("'", "''")  # noqa: E731
    powershell(f"$s=(New-Object -ComObject WScript.Shell).CreateShortcut('{q(lnk)}');"
               f"$s.TargetPath='{q(destino)}';$s.WorkingDirectory='{q(carpeta)}';"
               f"$s.IconLocation='{q(destino)},0';$s.Save()")


def tamano(carpeta: Path) -> int:
    return sum(f.stat().st_size for f in carpeta.rglob("*") if f.is_file())


def registrar(destino: Path, total: int) -> None:
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG) as k:
        for nombre, valor in (("DisplayName", APP), ("DisplayVersion", VERSION), ("Publisher", APP),
                              ("DisplayIcon", str(destino / EXE)), ("InstallLocation", str(destino)),
                              ("UninstallString", f'"{destino / "Desinstalar.exe"}" --desinstalar')):
            winreg.SetValueEx(k, nombre, 0, winreg.REG_SZ, valor)
        winreg.SetValueEx(k, "EstimatedSize", 0, winreg.REG_DWORD, total // 1024)
        winreg.SetValueEx(k, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(k, "NoRepair", 0, winreg.REG_DWORD, 1)


def copiar(origen: Path, destino: Path, avance) -> None:
    archivos = [f for f in origen.rglob("*") if f.is_file()]
    total = sum(f.stat().st_size for f in archivos) or 1
    hecho = 0
    for f in archivos:
        d = destino / f.relative_to(origen)
        d.parent.mkdir(parents=True, exist_ok=True)
        with open(f, "rb") as a, open(d, "wb") as b:
            while bloque := a.read(8 * 1024 * 1024):
                b.write(bloque)
                hecho += len(bloque)
                avance(hecho / total, f.name)
        shutil.copystat(f, d)


def instalar(destino: Path, escritorio: bool, accesos_en: Path | None, avance) -> None:
    if destino.exists():
        shutil.rmtree(destino, ignore_errors=True)  # reinstalación limpia
    copiar(ORIGEN, destino, avance)
    if getattr(sys, "frozen", False):  # el mismo instalador hace de desinstalador
        shutil.copy2(sys.executable, destino / "Desinstalar.exe")
    menu = (accesos_en or MENU)
    acceso_directo(menu / f"{APP}.lnk", destino / EXE, destino)
    if escritorio:
        acceso_directo((accesos_en or ESCRITORIO) / f"{APP}.lnk", destino / EXE, destino)
    registrar(destino, tamano(destino))


def desinstalar(accesos_en: Path | None = None) -> Path | None:
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, REG) as k:
            destino = Path(winreg.QueryValueEx(k, "InstallLocation")[0])
    except OSError:
        destino = DESTINO
    for carpeta in ((accesos_en,) if accesos_en else (MENU, ESCRITORIO)):
        (carpeta / f"{APP}.lnk").unlink(missing_ok=True)
    try:
        winreg.DeleteKey(winreg.HKEY_CURRENT_USER, REG)
    except OSError:
        pass
    if destino.exists():
        yo = Path(sys.executable).resolve()
        if yo.parent == destino.resolve():
            # no se puede borrar el .exe que está corriendo: se borra la carpeta apenas se cierre
            subprocess.Popen(f'cmd /c ping -n 3 127.0.0.1 >nul & rmdir /s /q "{destino}"',
                             creationflags=SIN_VENTANA, shell=False)
        else:
            shutil.rmtree(destino, ignore_errors=True)
    return destino


# ---------------------------------------------------------------- ventana
class Instalador(tk.Tk):
    def __init__(self):
        super().__init__()
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:  # noqa: BLE001
            pass
        self.k = self.winfo_fpixels("1i") / 96.0
        self.title(f"Instalar {APP}")
        self.geometry(f"{self.px(640)}x{self.px(540)}")
        self.resizable(False, False)
        self.configure(bg=FONDO)
        if ICONO.exists():
            try:
                self.iconbitmap(default=str(ICONO))
            except tk.TclError:
                pass
        import tkinter.font as tkfont
        fam = set(tkfont.families(self))
        self.f_tit = "Bahnschrift SemiBold Condensed" if "Bahnschrift SemiBold Condensed" in fam else "Segoe UI Semibold"
        st = ttk.Style(self)
        st.theme_use("clam")
        st.configure("TEntry", fieldbackground=CAMPO, foreground=TEXTO, bordercolor=LINEA, lightcolor=CAMPO,
                     darkcolor=CAMPO, insertcolor=TEXTO, padding=self.px(6))
        st.configure("Horizontal.TProgressbar", background=BRASA, troughcolor=CAMPO, bordercolor=LINEA,
                     lightcolor=BRASA, darkcolor=BRASA2, thickness=self.px(14))
        self.carpeta = tk.StringVar(value=str(DESTINO))
        self.escritorio = tk.BooleanVar(value=True)
        self.ya_vb = vbcable_instalado()
        self.con_vb = tk.BooleanVar(value=bool(VBCABLE) and not self.ya_vb)
        self.abrir = tk.BooleanVar(value=True)
        self.after(50, self._barra_oscura)
        self.pantalla_inicio()

    def px(self, n):
        return round(n * self.k)

    def fuente(self, tam, peso="normal"):
        return ("Segoe UI", -self.px(tam), peso)

    def _barra_oscura(self):
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            v = ctypes.c_int(1)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(v), ctypes.sizeof(v))
            ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x0027)
        except Exception:  # noqa: BLE001
            pass

    def limpiar(self):
        for w in self.winfo_children():
            w.destroy()

    def etiqueta(self, padre, texto, tam=14, color=TEXTO, peso="normal", fondo=FONDO, **kw):
        return tk.Label(padre, text=texto, font=self.fuente(tam, peso), fg=color, bg=fondo, anchor="w",
                        justify="left", **kw)

    def boton(self, padre, texto, cmd, primario=False):
        if primario:
            return tk.Button(padre, text=texto.upper(), command=cmd, relief="flat", bd=0, cursor="hand2",
                             font=(self.f_tit, -self.px(22)), bg=BRASA, fg="#ffffff", activebackground=BRASA2,
                             activeforeground="#ffffff", padx=self.px(26), pady=self.px(6), highlightthickness=0)
        return tk.Button(padre, text=texto, command=cmd, relief="flat", bd=0, cursor="hand2", font=self.fuente(14),
                         bg=CAMPO, fg=TEXTO, activebackground=LINEA, activeforeground=TEXTO, padx=self.px(16),
                         pady=self.px(8), highlightthickness=0)

    def marca(self, padre, texto, var):
        return tk.Checkbutton(padre, text=texto, variable=var, font=self.fuente(14), bg=PANEL, fg=TEXTO,
                              activebackground=PANEL, activeforeground=TEXTO, selectcolor=CAMPO, bd=0,
                              highlightthickness=0, cursor="hand2", anchor="w", justify="left",
                              wraplength=self.px(540))

    def titulo(self, texto, sub=""):
        cab = tk.Frame(self, bg=FONDO)
        cab.pack(fill="x", padx=self.px(28), pady=(self.px(24), 0))
        logo = tk.Canvas(cab, width=self.px(34), height=self.px(34), bg=FONDO, highlightthickness=0)
        logo.pack(side="left", padx=(0, self.px(12)))
        P = self.px
        logo.create_rectangle(P(2), P(4), P(19), P(17), fill=ORO, outline="")
        logo.create_polygon(P(5), P(16), P(4), P(22), P(11), P(16), fill=ORO, outline="")
        logo.create_rectangle(P(13), P(14), P(32), P(27), fill=BRASA, outline="")
        logo.create_polygon(P(27), P(26), P(29), P(32), P(22), P(26), fill=BRASA, outline="")
        tk.Label(cab, text=texto, font=(self.f_tit, -self.px(34)), fg=TEXTO, bg=FONDO).pack(side="left")
        if sub:
            self.etiqueta(self, sub, 14, SUAVE, wraplength=self.px(580)).pack(fill="x", padx=self.px(28),
                                                                              pady=(self.px(6), 0))

    def tarjeta(self, titulo):
        t = tk.Frame(self, bg=PANEL, highlightthickness=1, highlightbackground=LINEA)
        t.pack(fill="x", padx=self.px(28), pady=(self.px(16), 0))
        c = tk.Frame(t, bg=PANEL)
        c.pack(fill="x", padx=self.px(16), pady=self.px(14))
        tk.Label(c, text=titulo, font=(self.f_tit, -self.px(20)), fg=TEXTO, bg=PANEL, anchor="w").pack(fill="x")
        return c

    def pie(self):
        b = tk.Frame(self, bg=FONDO)
        b.pack(side="bottom", fill="x", padx=self.px(28), pady=self.px(22))
        return b

    def pantalla_inicio(self):
        self.limpiar()
        self.titulo("VOXBRIDGE", "Tu voz, sin fronteras. Traductor de voz y texto para reuniones: español con inglés, "
                                 "francés, portugués, chino, alemán, japonés e hindi. Funciona en tu PC, sin internet y "
                                 "sin cuentas.")
        c = self.tarjeta("Dónde instalar")
        fila = tk.Frame(c, bg=PANEL)
        fila.pack(fill="x", pady=(self.px(8), 0))
        ttk.Entry(fila, textvariable=self.carpeta, font=self.fuente(13)).pack(side="left", fill="x", expand=True)
        self.boton(fila, "Cambiar…", self.elegir).pack(side="left", padx=(self.px(8), 0))
        self.etiqueta(c, "Ocupa unos 5 GB.", 13, SUAVE, fondo=PANEL).pack(fill="x", pady=(self.px(6), 0))

        o = self.tarjeta("Opciones")
        self.marca(o, "Crear acceso directo en el escritorio", self.escritorio).pack(fill="x", pady=(self.px(8), 0))
        if self.ya_vb:
            self.etiqueta(o, "✓  VB-CABLE ya está instalado en esta PC.", 14, OK, fondo=PANEL).pack(
                fill="x", pady=(self.px(8), 0))
        elif VBCABLE:
            self.marca(o, "Instalar VB-CABLE, el micrófono virtual para que la reunión escuche la traducción",
                       self.con_vb).pack(fill="x", pady=(self.px(8), 0))
            self.etiqueta(o, "VB-CABLE es de VB-Audio Software (www.vb-cable.com) y se instala con su propio "
                             "instalador oficial, sin modificar. Es donationware: las donaciones son bienvenidas. "
                             "Windows va a pedir permiso de administrador y después hay que reiniciar la PC.",
                          12, SUAVE, fondo=PANEL, wraplength=self.px(530)).pack(fill="x", padx=(self.px(24), 0))

        b = self.pie()
        self.boton(b, "Instalar", self.empezar, primario=True).pack(side="right")
        self.boton(b, "Cancelar", self.destroy).pack(side="right", padx=self.px(10))

    def elegir(self):
        d = filedialog.askdirectory(initialdir=self.carpeta.get())
        if d:
            self.carpeta.set(str(Path(d) / CLAVE) if Path(d).name != CLAVE else d)

    def empezar(self):
        if not (ORIGEN / EXE).exists():
            messagebox.showerror(APP, "No encuentro la carpeta 'contenido'. Descomprimí todo el zip antes de instalar.")
            return
        destino = Path(self.carpeta.get())
        self.limpiar()
        self.titulo("Instalando…", "Copiando el programa y sus modelos. Puede tardar unos minutos.")
        self.barra = ttk.Progressbar(self, mode="determinate", maximum=1000)
        self.barra.pack(fill="x", padx=self.px(28), pady=(self.px(36), self.px(10)))
        self.detalle = self.etiqueta(self, "", 13, SUAVE)
        self.detalle.pack(fill="x", padx=self.px(28))

        def avance(frac, nombre):
            self.after(0, lambda: (self.barra.configure(value=frac * 1000),
                                   self.detalle.configure(text=f"{frac * 100:4.0f} %   {nombre}")))

        def trabajo():
            try:
                instalar(destino, self.escritorio.get(), None, avance)
                vb = None
                if self.con_vb.get() and not self.ya_vb:
                    self.after(0, lambda: self.detalle.configure(text="Instalando VB-CABLE (aceptá el permiso de Windows)…"))
                    vb = instalar_vbcable()
                self.after(0, lambda: self.pantalla_fin(destino, vb))
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                self.after(0, lambda: (messagebox.showerror(APP, f"No se pudo instalar:\n{msg}"), self.destroy()))
        threading.Thread(target=trabajo, daemon=True).start()

    def pantalla_fin(self, destino, vb):
        self.limpiar()
        self.titulo("¡Listo!", f"{APP} quedó instalado. Lo encontrás en el menú Inicio"
                    + (" y en el escritorio." if self.escritorio.get() else "."))
        if vb is True:
            self.etiqueta(self, "VB-CABLE quedó instalado. Reiniciá la PC antes de usar VoxBridge para hablar en la "
                                "reunión.", 14, ORO, wraplength=self.px(580)).pack(fill="x", padx=self.px(28),
                                                                                    pady=(self.px(16), 0))
        elif vb is False:
            self.etiqueta(self, "VB-CABLE no se instaló porque se canceló el permiso. Podés instalarlo después desde "
                                "la carpeta VBCABLE del zip: clic derecho en el instalador y Ejecutar como "
                                "administrador.", 14, ORO, wraplength=self.px(580)).pack(
                fill="x", padx=self.px(28), pady=(self.px(16), 0))
        caja = tk.Frame(self, bg=PANEL)
        caja.pack(fill="x", padx=self.px(28), pady=self.px(18))
        self.marca(caja, "Abrir VoxBridge ahora", self.abrir).pack(fill="x", padx=self.px(14), pady=self.px(10))
        self.boton(self.pie(), "Terminar", lambda: self.terminar(destino), primario=True).pack(side="right")

    def terminar(self, destino):
        if self.abrir.get():
            subprocess.Popen([str(destino / EXE)], cwd=str(destino))
        self.destroy()


def main():
    args = sys.argv[1:]
    accesos = Path(args[args.index("--sin-accesos-en") + 1]) if "--sin-accesos-en" in args else None
    if "--desinstalar" in args or Path(sys.executable).stem.lower() == "desinstalar":
        if "--auto" in args or messagebox.askyesno(APP, f"¿Desinstalar {APP}?\n\n(VB-CABLE no se toca: si querés "
                                                         "sacarlo, usá su propio instalador.)"):
            d = desinstalar(accesos)
            avisar("DESINSTALADO", d)
            if "--auto" not in args:
                messagebox.showinfo(APP, "Listo, se desinstaló.")
        return
    if "--auto" in args:  # instalación sin ventana (pruebas)
        destino = Path(args[args.index("--auto") + 1])
        instalar(destino, True, accesos, lambda f, n: None)
        avisar("INSTALADO", destino)
        return
    Instalador().mainloop()


if __name__ == "__main__":
    main()
