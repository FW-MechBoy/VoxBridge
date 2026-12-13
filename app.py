"""VoxBridge: traductor de voz local para reuniones. Vos hablás en un idioma y la reunión es en otro (español, inglés,
francés, portugués, alemán, chino, japonés o hindi). Sin nube, sin claves."""
from __future__ import annotations

import ctypes
import json
import math
import os
import re
import sys
import threading
import time
import tkinter as tk
import tkinter.font as tkfont
from pathlib import Path
from tkinter import messagebox, ttk

import textos
from textos import T

import sounddevice as sd

from direccion import Direccion
from motores import (BASE, IDIOMAS_MULTI, hay_gpu, Reconocedor, Sintetizador, SintetizadorClon, SintetizadorMulti,
                     Traductor, iniciar_servidor_clon, iniciar_servidor_multi, remuestrear)

try:  # letra nítida en pantallas con escala (125 %, 150 %…)
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:  # noqa: BLE001
    pass

NOMBRE = "VoxBridge"  # nombre del programa: se cambia solo acá
ESLOGAN = "Tu voz, sin fronteras."
CONFIG = BASE / "config.json"
AQUI = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent))

VOCES_EN = {
    "Michael · hombre, natural (recomendada)": "am_michael",
    "Adam · hombre, voz profunda": "am_adam",
    "Onyx · hombre, grave": "am_onyx",
    "Vigilante · grave y rasposo": "estilo:vigilante",
    "Fenrir · hombre, grave y áspero": "am_fenrir",
    "Eric · hombre, claro": "am_eric",
    "Liam · hombre, joven": "am_liam",
    "George · hombre, inglés británico": "bm_george",
    "Daniel · hombre, inglés británico": "bm_daniel",
}
if not os.getenv("TRADUCTOR_SIN_CLON") and (Path(__file__).resolve().parent / "seedvc" / "runs" / "lucas" / "ft_model.pth").exists():
    VOCES_EN = {**dict(list(VOCES_EN.items())[:3]), "Mi voz (entrenada con tu grabación)": "estilo:clon",
                **dict(list(VOCES_EN.items())[3:])}

MODELOS_OIDO = (["small", "large-v3-turbo"] if os.getenv("TRADUCTOR_WHISPER")
                else ["small", "medium", "large-v3-turbo", "large-v3"])

VOCES_ES = {"Alex · hombre": "em_alex", "Santa · hombre, voz grave": "em_santa"}

# idiomas: nombre, en minúscula, sigla, saludo del dibujo, frase de prueba
IDIOMAS = {
    "es": ("Español", "español", "ES", "Hola", "Hola a todos, un gusto conocerlos. Me alegra estar acá hoy."),
    "en": ("Inglés", "inglés", "EN", "Hello", "Hello everyone, nice to meet you. I'm glad to be here today."),
    "fr": ("Francés", "francés", "FR", "Bonjour", "Bonjour à tous, ravi de vous rencontrer. Je suis content d'être ici."),
    "pt": ("Portugués", "portugués", "PT", "Olá", "Olá a todos, prazer em conhecê-los. Fico feliz de estar aqui hoje."),
    "de": ("Alemán", "alemán", "DE", "Hallo", "Hallo zusammen, schön euch kennenzulernen. Ich freue mich, heute hier zu sein."),
    "zh": ("Chino", "chino", "ZH", "你好", "大家好，很高兴认识你们。今天很高兴来到这里。"),
    "ja": ("Japonés", "japonés", "JA", "こんにちは", "皆さん、こんにちは。お会いできてうれしいです。"),
    "hi": ("Hindi", "hindi", "HI", "नमस्ते", "सभी को नमस्ते, आपसे मिलकर खुशी हुई। आज यहाँ आकर अच्छा लगा।"),
}
VOCES_IDIOMA = {
    "es": VOCES_ES,
    "en": VOCES_EN,
    "fr": {"Siwis · mujer": "ff_siwis"},
    "pt": {"Alex · hombre, Brasil": "pm_alex", "Santa · hombre, Brasil": "pm_santa", "Dora · mujer, Brasil": "pf_dora"},
    "de": {"Thorsten · hombre": "piper:thorsten"},
    "zh": {"Yunxi · hombre": "zm_yunxi", "Yunjian · hombre": "zm_yunjian", "Xiaoxiao · mujer": "zf_xiaoxiao"},
    "ja": {"Kumo · hombre": "jm_kumo", "Alpha · mujer": "jf_alpha"},
    "hi": {"Omega · hombre": "hm_omega", "Psi · hombre": "hm_psi", "Alpha · mujer": "hf_alpha"},
}
CLON = "Mi voz (entrenada con tu grabación)"


def voces_llegada(idioma):
    """Voces con que te llega la traducción en tu idioma (las voces normales, sin estilos ni tu voz)."""
    return {k: v for k, v in VOCES_IDIOMA[idioma].items() if not v.startswith("estilo:")}


if CLON in VOCES_EN:  # tu voz sirve en todos los idiomas
    for _k, _d in VOCES_IDIOMA.items():
        if _k != "en":
            VOCES_IDIOMA[_k] = {CLON: "estilo:clon", **_d}

LAUNCHER = {
    "oscuro": dict(fondo="#0d0b0a", panel="#171210", campo="#211a17", linea="#30261f", texto="#f4ede5",
                   suave="#bcae9f", oro="#e6bd6e", acento="#ff6a3d", acento2="#d63c1c", sel="#2a1f1a",
                   arte1="#46170f", arte2="#0d0b0a", ok="#3ccf7c", error="#ff6b5e", aviso="#e6bd6e",
                   apagado="#3a2c25", sobre="#ffffff", tile="#211a17"),
    "claro": dict(fondo="#eceef1", panel="#ffffff", campo="#f5f6f8", linea="#dfe2e6", texto="#1a1714",
                  suave="#5a524a", oro="#9a6412", acento="#d8431f", acento2="#b8341a", sel="#fbe9e2",
                  arte1="#ffd3c0", arte2="#f6f1ec", ok="#1f8f4e", error="#c62828", aviso="#9a6412",
                  apagado="#d9d4cf", sobre="#ffffff", tile="#f5f6f8"),
}
TARJETAS = {
    "oscuro": dict(fondo="#0f0f11", panel="#18181b", campo="#26262b", linea="#33333a", texto="#ffffff",
                   suave="#b1b1ba", oro="#ff9a4f", acento="#ff4f6d", acento2="#e23a58", sel="#2a2a30",
                   arte1="#3a1420", arte2="#0f0f11", ok="#4fd1a5", error="#ff6b6b", aviso="#ffb02e",
                   apagado="#2e2e34", sobre="#ffffff", tile="#1f1f23"),
    "claro": dict(fondo="#f4f4f6", panel="#ffffff", campo="#e8e8ec", linea="#d6d6dc", texto="#141416",
                  suave="#595963", oro="#c2410c", acento="#e23a58", acento2="#c42a47", sel="#fde7ec",
                  arte1="#ffd0d9", arte2="#f4f4f6", ok="#1f8f4e", error="#c62828", aviso="#9a6412",
                  apagado="#dcdce2", sobre="#ffffff", tile="#ffffff"),
}
PANEL = {
    "oscuro": dict(fondo="#0b0d10", panel="#14181c", campo="#1f252b", linea="#2a3138", texto="#f2f5f7",
                   suave="#aeb8bf", oro="#37d1e8", acento="#37d1e8", acento2="#22b3c9", sel="#16323a",
                   arte1="#0e3a44", arte2="#0b0d10", ok="#3ccf7c", error="#ff6b5e", aviso="#f2c14e",
                   apagado="#262b31", sobre="#06222a", tile="#1f252b"),
    "claro": dict(fondo="#eef1f4", panel="#ffffff", campo="#f1f4f6", linea="#d5dbe0", texto="#14191d",
                  suave="#4f5a62", oro="#0b8ea3", acento="#0fa5bd", acento2="#0b8ea3", sel="#dff5f9",
                  arte1="#bfeef6", arte2="#f3f7f9", ok="#1f8f4e", error="#c62828", aviso="#9a6412",
                  apagado="#d5dbe0", sobre="#ffffff", tile="#f1f4f6"),
}
TEMAS = {"launcher": LAUNCHER, "tarjetas": TARJETAS, "panel": PANEL}
# clave, nombre, descripción, colores de muestra
DISENOS = [
    ("launcher", "Launcher", "Un botón grande para arrancar y los modos a la izquierda.", ("#0d0b0a", "#ff6a3d", "#e6bd6e")),
    ("tarjetas", "Ida y vuelta", "Inicio con tarjetas de colores: tocás una y arranca.", ("#0f0f11", "#ff4f6d", "#2f8cff")),
    ("panel", "Panel sobre la reunión", "Una ventanita que flota arriba de Teams, Zoom o Meet.", ("#0b0d10", "#37d1e8", "#f2f5f7")),
]
LETRA_ASIA = {"ja": "Yu Gothic UI", "zh": "Microsoft YaHei UI"}
LETRAS = {"launcher": ("Bahnschrift SemiBold Condensed", "normal"), "tarjetas": ("Segoe UI Variable Display", "bold"),
          "panel": ("Segoe UI Variable Display", "bold")}

# clave, título, subtítulo, ícono (Segoe Fluent Icons), direcciones que arranca
MODOS = [
    ("vivo", "Reunión en vivo", "Hablás y escuchás traducido", "", ("sal", "ent")),
    ("escuchar", "Solo escuchar", "Te llega en {mi}", "", ("ent",)),
    ("hablar", "Solo hablar", "Salís en {n}", "", ("sal",)),
]
DESCRIPCION = {
    "vivo": "Hablás en {mi} y te escuchan en {n}. Lo que dicen en {n} te llega en {mi} a los auriculares.",
    "escuchar": "Lo que dicen en {n} en la reunión te llega en {mi} a los auriculares. Tu micrófono no se toca.",
    "hablar": "Hablás en {mi} y en la reunión te escuchan en {n}, con una voz natural.",
}
PESTANAS = [("inicio", "Inicio"), ("charla", "Conversación"), ("texto", "Traductor de texto"),
            ("voces", "Voces"), ("ajustes", "Ajustes")]


def dispositivos(tipo: str) -> list[tuple[int, str]]:
    mme = next(i for i, h in enumerate(sd.query_hostapis()) if "MME" in h["name"])
    canal = "max_input_channels" if tipo == "in" else "max_output_channels"
    return [(i, d["name"]) for i, d in enumerate(sd.query_devices())
            if d["hostapi"] == mme and d[canal] > 0]


def buscar(lista, patron: str, excluir: str | None = None) -> str:
    for _, n in lista:
        if re.search(patron, n, re.I) and not (excluir and re.search(excluir, n, re.I)):
            return n
    return lista[0][1] if lista else ""


def mezclar(a: str, b: str, f: float) -> str:
    ca = [int(a[i:i + 2], 16) for i in (1, 3, 5)]
    cb = [int(b[i:i + 2], 16) for i in (1, 3, 5)]
    return "#%02x%02x%02x" % tuple(round(x + (y - x) * max(0.0, min(1.0, f))) for x, y in zip(ca, cb))


class VarT(tk.StringVar):
    """Se ve en el idioma de la pantalla; el programa la lee y la escribe en español."""

    def __init__(self, master=None, value=None):
        super().__init__(master)
        if value is not None:
            self.set(value)

    def get(self):
        return textos.a_espanol(super().get())

    def set(self, value):
        return super().set(T(value))


class TuVoz:
    """"Mi voz" elegida: nunca habla con otra voz. Si tu voz todavía está cargando, espera a que esté lista."""

    def __init__(self, app, idioma):
        self.app, self.idioma = app, idioma
        self.voz, self.estilo = None, None

    @property
    def sr(self):
        return self.app.esperar_tu_voz(self.idioma).sr

    def sintetizar(self, texto):
        return self.app.esperar_tu_voz(self.idioma).sintetizar(texto)


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.k = self.winfo_fpixels("1i") / 96.0  # escala de pantalla
        self.title(f"{NOMBRE} · {ESLOGAN}")
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{min(self.px(1180), sw - self.px(40))}x{min(self.px(760), sh - self.px(90))}")
        self.minsize(min(self.px(1080), sw - self.px(40)), min(self.px(660), sh - self.px(90)))
        ico = AQUI / "icono.ico"
        if ico.exists():
            try:
                self.iconbitmap(default=str(ico))
            except tk.TclError:
                pass

        self.motores = None
        self.clon = None
        self.servidor_clon = None
        self.cargando_clon = False
        self.servidor_multi = None  # tu voz directa en portugués, alemán, chino, japonés e hindi
        self.multi_listo = False
        self.cargando_multi = False
        self.dirs: dict[str, Direccion] = {}
        self.cfg = json.loads(CONFIG.read_text("utf-8")) if CONFIG.exists() else {}
        self.refrescar_dispositivos()

        self.familias = set(tkfont.families(self))
        self.f_ico = "Segoe Fluent Icons" if "Segoe Fluent Icons" in self.familias else "Segoe MDL2 Assets"
        self.tema = self.cfg.get("tema", "oscuro") if self.cfg.get("tema") in ("oscuro", "claro") else "oscuro"
        self.diseno = self.cfg.get("diseno") if self.cfg.get("diseno") in TEMAS else "launcher"
        self.t = TEMAS[self.diseno][self.tema]
        self._letras: dict[int, tkfont.Font] = {}
        self._fuentes: dict[tuple, tkfont.Font] = {}  # letras del texto común (cambian con el idioma de la pantalla)
        self.panel = None
        self.subtitulo = None
        self._sub_job = None
        self.modo = self.cfg.get("modo", "vivo") if self.cfg.get("modo") in {m[0] for m in MODOS} else "vivo"
        self.pagina = "inicio"
        self._pintados: list[tuple[tk.Misc, dict]] = []
        self._extras: list = []
        self._estado = ("Cargando…", "aviso")
        self._ultimo = None
        self.cbs: dict[str, list[ttk.Combobox]] = {}
        self.estilo = ttk.Style(self)
        self.estilo.theme_use("clam")

        self.modelo = tk.StringVar(value=self.cfg.get("modelo", "large-v3-turbo" if hay_gpu() else "small"))
        self.oirme = tk.BooleanVar(value=self.cfg.get("oirme", True))
        self.v = {}
        for clave, patron, excl in (("sal_in", r"Logitech|Micr[oó]fono", "CABLE"),
                                    ("sal_out", r"CABLE Input|CABLE In ", r"CABLE[ -]?[BCD]"),
                                    ("sal_mon", r"Altavoces \(Logitech|Auricular|Headphone|Headset", "CABLE"),
                                    ("ent_out", r"Altavoces \(Logitech|Auricular|Headphone|Headset", "CABLE")):
            self.v[clave] = tk.StringVar(value=self._inicial(clave, patron, excl))
        self.mi = self.cfg.get("mi_idioma") if self.cfg.get("mi_idioma") in IDIOMAS else "es"  # el idioma en que hablás
        self.idioma = self.cfg.get("idioma") if self.cfg.get("idioma") in IDIOMAS else "en"  # el de la reunión
        if self.idioma == self.mi:
            self.idioma = "en" if self.mi != "en" else "es"
        textos.poner(self.mi)  # la pantalla sale en el idioma en que hablás
        self.title(T(f"{NOMBRE} · {ESLOGAN}"))
        self.mi_var = VarT(value=IDIOMAS[self.mi][0])
        self.voces_llegada = dict(self.cfg.get("voces_llegada") or {})
        self.voces_llegada.setdefault("es", self.cfg.get("voz_es"))
        self.voces_elegidas = dict(self.cfg.get("voces_reunion") or {})
        self.voces_elegidas.setdefault("en", self.cfg.get("voz_en"))
        self.idioma_var = VarT(value=IDIOMAS[self.idioma][0])
        self._por_idioma = {}  # widget: plantilla (o función) que cambia de texto con el idioma
        _v = self.voces_elegidas.get(self.idioma)
        self.voz_en = VarT(value=_v if _v in self.voces() else next(iter(self.voces())))
        _v = self.voces_llegada.get(self.mi)
        self.voz_es = VarT(value=_v if _v in voces_llegada(self.mi) else next(iter(voces_llegada(self.mi))))

        self.armar_cabecera()
        cuerpo = self.p(tk.Frame(self), bg="fondo")
        cuerpo.pack(fill="both", expand=True)
        self.armar_modos(cuerpo)
        self.contenido = self.p(tk.Frame(cuerpo), bg="fondo")
        self.contenido.pack(side="left", fill="both", expand=True)
        self.paginas = {k: self.p(tk.Frame(self.contenido), bg="fondo") for k, _ in PESTANAS + [("inicio2", "")]}
        self.armar_inicio(self.paginas["inicio"])
        self.armar_inicio_tarjetas(self.paginas["inicio2"])
        self.armar_charla(self.paginas["charla"])
        self.armar_texto(self.paginas["texto"])
        self.armar_voces(self.paginas["voces"])
        self.armar_ajustes(self.paginas["ajustes"])
        self.aplicar_diseno(self.diseno, inicio=True)

        self.protocol("WM_DELETE_WINDOW", self.cerrar)
        self.after(50, lambda: self._barra_de_titulo(self.tema == "oscuro"))
        self.after(300, self.cargar)

    # ------------------------------------------------------------ medidas, letras y colores
    def px(self, n: float) -> int:
        return round(n * self.k)

    def fuente(self, tam: float, peso: str = "normal", familia: str | None = None):
        if familia:
            return (familia, -self.px(tam), peso)
        clave = (self.px(tam), peso)
        if clave not in self._fuentes:
            self._fuentes[clave] = tkfont.Font(self, family=self._familia_texto(), size=-clave[0], weight=peso)
        return self._fuentes[clave]

    def _familia_texto(self):
        """Segoe UI; en japonés y chino, una letra hecha para ese idioma (si no, quedan letras separadas)."""
        fam = LETRA_ASIA.get(textos.ui)
        return fam if fam in self.familias else "Segoe UI"

    def titular(self, tam: float):
        """Letra de títulos del diseño elegido (se actualiza sola al cambiar de diseño)."""
        n = self.px(tam)
        if n not in self._letras:
            fam, peso = self._familia_titulos()
            self._letras[n] = tkfont.Font(self, family=fam, size=-n, weight=peso)
        return self._letras[n]

    def _familia_titulos(self):
        if LETRA_ASIA.get(textos.ui) in self.familias:
            return LETRA_ASIA[textos.ui], "bold"
        fam, peso = LETRAS[self.diseno]
        if fam not in self.familias:
            fam, peso = "Segoe UI Semibold" if self.diseno == "launcher" else "Segoe UI", peso
        return fam, peso

    def p(self, w, **roles):
        """Registra un widget con sus colores por rol (bg="panel", fg="texto"…) para poder cambiar de tema."""
        self._pintados.append((w, roles))
        return w

    def aplicar_tema(self):
        self.t = TEMAS[self.diseno][self.tema]
        for w, roles in self._pintados:
            try:
                w.configure(**{op: self.t[tok] for op, tok in roles.items()})
            except tk.TclError:
                pass
        t, st = self.t, self.estilo
        st.configure("TCombobox", fieldbackground=t["campo"], background=t["campo"], foreground=t["texto"],
                     arrowcolor=t["texto"], bordercolor=t["linea"], lightcolor=t["campo"], darkcolor=t["campo"],
                     selectbackground=t["campo"], selectforeground=t["texto"], padding=(self.px(8), self.px(5)),
                     arrowsize=self.px(14))
        st.map("TCombobox", fieldbackground=[("readonly", t["campo"])], foreground=[("readonly", t["texto"])],
               selectbackground=[("readonly", t["campo"])], selectforeground=[("readonly", t["texto"])],
               background=[("active", t["sel"]), ("readonly", t["campo"])], bordercolor=[("focus", t["acento"])])
        st.configure("Vertical.TScrollbar", background=t["campo"], troughcolor=t["panel"], bordercolor=t["panel"],
                     arrowcolor=t["suave"], lightcolor=t["campo"], darkcolor=t["campo"], gripcount=0)
        st.map("Vertical.TScrollbar", background=[("active", t["sel"])])
        self.option_add("*TCombobox*Listbox.background", t["campo"])
        self.option_add("*TCombobox*Listbox.foreground", t["texto"])
        self.option_add("*TCombobox*Listbox.selectBackground", t["acento"])
        self.option_add("*TCombobox*Listbox.selectForeground", t["sobre"])
        self.option_add("*TCombobox*Listbox.font", self.fuente(14))
        for lista in self.cbs.values():
            for cb in lista:
                try:
                    pop = cb.tk.eval(f"ttk::combobox::PopdownWindow {cb}")
                    cb.tk.call(f"{pop}.f.l", "configure", "-background", t["campo"], "-foreground", t["texto"],
                               "-selectbackground", t["acento"], "-selectforeground", t["sobre"])
                except tk.TclError:
                    pass
        for f in self._extras:
            f()

    def cambiar_tema(self):
        self.tema = "claro" if self.tema == "oscuro" else "oscuro"
        self.aplicar_tema()
        self._barra_de_titulo(self.tema == "oscuro")
        self.guardar()

    def _barra_de_titulo(self, oscuro: bool):
        """Barra de título de Windows oscura o clara, igual que el resto de la ventana."""
        try:
            hwnd = ctypes.windll.user32.GetParent(self.winfo_id())
            v = ctypes.c_int(1 if oscuro else 0)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(v), ctypes.sizeof(v))
            ctypes.windll.user32.SetWindowPos(hwnd, 0, 0, 0, 0, 0, 0x0027)  # redibuja el marco sin mover ni achicar
        except Exception:  # noqa: BLE001
            pass

    def boton(self, padre, texto, cmd, primario=False, **kw):
        b = tk.Button(padre, command=cmd, relief="flat", bd=0, cursor="hand2", highlightthickness=0,
                      font=self.fuente(14, "bold" if primario else "normal"), padx=self.px(14), pady=self.px(7), **kw)
        if primario:
            self.p(b, bg="acento", fg="sobre", activebackground="acento2", activeforeground="sobre", disabledforeground="suave")
        else:
            self.p(b, bg="campo", fg="texto", activebackground="sel", activeforeground="texto", disabledforeground="suave")
        if texto:
            self.por_idioma(b, texto)
        return b

    def etiqueta(self, padre, texto="", tam=14, peso="normal", rol="texto", fondo="panel", **kw):
        w = self.p(tk.Label(padre, font=self.fuente(tam, peso), anchor="w", justify="left", **kw), bg=fondo, fg=rol)
        if texto:
            self.por_idioma(w, texto)
        return w

    def tarjeta(self, padre, **kw):
        return self.p(tk.Frame(padre, highlightthickness=1, **kw), bg="panel", highlightbackground="linea",
                      highlightcolor="linea")

    def voces(self):
        return VOCES_IDIOMA[self.idioma]

    def f(self, plantilla):
        """El texto en el idioma de la pantalla, con {n} (inglés), {N} (Inglés), {S} (EN) del idioma de la reunión y
        {mi}, {MN}, {MS} del tuyo. Si es una función, devuelve lo que ella arme."""
        if callable(plantilla):
            return plantilla()
        N, n = textos.nombre(self.idioma)
        MN, mi = textos.nombre(self.mi)
        return T(plantilla).format(n=n, N=N, S=IDIOMAS[self.idioma][2], mi=mi, MN=MN, MS=IDIOMAS[self.mi][2])

    def por_idioma(self, w, plantilla):
        """Pone el texto y lo anota para cambiarlo cuando cambian los idiomas."""
        self._por_idioma[w] = plantilla
        w.configure(text=self.f(plantilla))
        return w

    def selector_idioma(self, padre, ancho=10):
        cb = ttk.Combobox(padre, textvariable=self.idioma_var, values=[T(v[0]) for v in IDIOMAS.values()],
                          state="readonly", width=ancho, font=self.fuente(14))
        cb.bind("<<ComboboxSelected>>", lambda e: self.cambiar_idioma())
        self.cbs.setdefault("idioma", []).append(cb)
        return cb

    def selector_mi(self, padre, ancho=10):
        cb = ttk.Combobox(padre, textvariable=self.mi_var, values=[T(v[0]) for v in IDIOMAS.values()],
                          state="readonly", width=ancho, font=self.fuente(14))
        cb.bind("<<ComboboxSelected>>", lambda e: self.cambiar_mi())
        self.cbs.setdefault("mi", []).append(cb)
        return cb

    def pares_texto(self):
        MN = IDIOMAS[self.mi][0]
        return [x for k, v in IDIOMAS.items() if k != self.mi for x in (f"{MN} → {v[0]}", f"{v[0]} → {MN}")]

    def motor_voz(self, idioma):
        """Sintetizador del idioma; los que no se usaron todavía se cargan al pedirlos."""
        if idioma not in self.motores:
            self.motores[idioma] = Sintetizador(idioma)
        return self.motores[idioma]

    def cambiar_idioma(self):
        nuevo = next(k for k, v in IDIOMAS.items() if v[0] == self.idioma_var.get())
        self.poner_idiomas(self.mi if nuevo != self.mi else self.idioma, nuevo)  # si elegís el tuyo, se intercambian

    def cambiar_mi(self):
        nuevo = next(k for k, v in IDIOMAS.items() if v[0] == self.mi_var.get())
        self.poner_idiomas(nuevo, self.idioma if nuevo != self.idioma else self.mi)

    def poner_ui(self, idioma):
        """Pasa toda la pantalla al idioma en que hablás."""
        vals = [(v, v.get()) for v in (self.mi_var, self.idioma_var, self.voz_en, self.voz_es, self.sentido)]
        textos.poner(idioma)
        for v, valor in vals:
            v.set(valor)
        for f in self._fuentes.values():
            f.configure(family=self._familia_texto())
        fam, peso = self._familia_titulos()
        for f in self._letras.values():
            f.configure(family=fam, weight=peso)
        self.title(T(f"{NOMBRE} · {ESLOGAN}"))
        for cb in self.cbs.get("idioma", []) + self.cbs.get("mi", []):
            cb.configure(values=[T(v[0]) for v in IDIOMAS.values()])
        self.aviso_texto.configure(text="")

    def poner_idiomas(self, mi, reunion):
        """Cambia tu idioma y/o el de la reunión: voces, textos y lo que esté andando."""
        if mi != textos.ui:
            self.poner_ui(mi)
        self.idioma_var.set(IDIOMAS[reunion][0])
        self.mi_var.set(IDIOMAS[mi][0])
        if (mi, reunion) == (self.mi, self.idioma):
            return
        self.voces_elegidas[self.idioma] = self.voz_en.get()
        self.voces_llegada[self.mi] = self.voz_es.get()
        cambio_mi = mi != self.mi
        self.mi, self.idioma = mi, reunion
        nuevo = reunion
        lista = list(self.voces())
        for cb in self.cbs.get("voz_en", []):
            cb.configure(values=[T(x) for x in lista])
        previa = self.voces_elegidas.get(nuevo)
        self.voz_en.set(previa if previa in lista else lista[0])
        llega = list(voces_llegada(mi))
        for cb in self.cbs.get("voz_es", []):
            cb.configure(values=[T(x) for x in llega])
        previa = self.voces_llegada.get(mi)
        self.voz_es.set(previa if previa in llega else llega[0])
        if cambio_mi:
            for cb in self.cbs.get("sentido", []):
                cb.configure(values=[T(x) for x in self.pares_texto()])
        self.sentido.set(f"{IDIOMAS[mi][0]} → {IDIOMAS[reunion][0]}")
        for w, pl in list(self._por_idioma.items()):
            try:
                w.configure(text=self.f(pl))
            except tk.TclError:
                pass
        corriendo = list(self.dirs)
        if corriendo:
            self.detener_todo()
        if self.motores:
            self.aplicar_voces()
            m, m2 = self.motor_voz(nuevo), self.motor_voz(mi)
            threading.Thread(target=lambda: (m.sintetizar(IDIOMAS[nuevo][3]), m2.sintetizar(IDIOMAS[mi][3]),
                                             self.motores["trad"].traducir("hola", mi, nuevo)), daemon=True).start()
            for c in corriendo:
                self.alternar(c)
        self.aplicar_tema()
        self.guardar()

    def combo(self, padre, clave, valores, var=None, ancho=24):
        if clave in ("voz_en", "voz_es", "sentido"):
            valores = [T(x) for x in valores]
        cb = ttk.Combobox(padre, textvariable=var or self.v[clave], values=valores, state="readonly", width=ancho,
                          font=self.fuente(14))
        self.cbs.setdefault(clave, []).append(cb)
        return cb

    def redondo(self, cv, x0, y0, x1, y1, r, **kw):
        r = max(0, min(r, (x1 - x0) / 2, (y1 - y0) / 2))
        pts = [x0 + r, y0, x1 - r, y0, x1, y0, x1, y0 + r, x1, y1 - r, x1, y1, x1 - r, y1, x0 + r, y1, x0, y1,
               x0, y1 - r, x0, y0 + r, x0, y0]
        return cv.create_polygon(pts, smooth=True, **kw)

    def degradado(self, cv, x0, y0, x1, y1, r, c1, c2):
        """Rectángulo redondeado con degradé vertical (de c1 arriba a c2 abajo)."""
        alto = max(1, y1 - y0)
        for y in range(int(y0), int(y1)):
            dy = 0
            if y < y0 + r:
                dy = y0 + r - y
            elif y > y1 - r:
                dy = y - (y1 - r)
            ins = r - math.sqrt(max(0, r * r - dy * dy)) if dy else 0
            cv.create_line(x0 + ins, y, x1 - ins, y, fill=mezclar(c1, c2, (y - y0) / alto))

    def esquinas(self, cv, x0, y0, x1, y1, r, color):
        """Tapa lo que se sale de las esquinas redondeadas."""
        for cx, cy, a0 in ((x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)):
            esq = (x0 if cx < (x0 + x1) / 2 else x1, y0 if cy < (y0 + y1) / 2 else y1)
            pts = [esq]
            for i in range(11):
                a = math.radians(a0 + 9 * i)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
            cv.create_polygon(pts, fill=color, outline=color)

    # ------------------------------------------------------------ cabecera, modos y páginas
    def armar_cabecera(self):
        cab = self.p(tk.Frame(self, height=self.px(56)), bg="fondo")
        cab.pack(fill="x")
        cab.pack_propagate(False)
        logo = self.p(tk.Canvas(cab, width=self.px(30), height=self.px(30), highlightthickness=0), bg="fondo")
        logo.pack(side="left", padx=(self.px(20), self.px(10)))

        def dibujar_logo():
            logo.delete("all")
            P = self.px
            self.redondo(logo, P(2), P(4), P(18), P(16), P(4), fill=self.t["oro"])
            logo.create_polygon(P(5), P(15), P(4), P(20), P(10), P(15), fill=self.t["oro"], outline="")
            self.redondo(logo, P(11), P(12), P(28), P(24), P(4), fill=self.t["acento"])
            logo.create_polygon(P(24), P(23), P(26), P(28), P(20), P(23), fill=self.t["acento"], outline="")
        self._extras.append(dibujar_logo)
        self.lbl_marca = self.p(tk.Label(cab, text=NOMBRE.upper(), font=self.titular(26)), bg="fondo", fg="texto")
        self.lbl_marca.pack(side="left")

        self.tabs = {}
        caja = self.p(tk.Frame(cab), bg="fondo")
        caja.pack(side="left", padx=(self.px(28), 0), fill="y")
        for k, txt in PESTANAS:
            f = self.p(tk.Frame(caja, cursor="hand2"), bg="fondo")
            f.pack(side="left", padx=(0, self.px(22)), fill="y")
            lab = self.por_idioma(tk.Label(f, font=self.fuente(15, "bold"), cursor="hand2"), txt)
            lab.pack(side="top", expand=True)
            raya = tk.Frame(f, height=self.px(3))
            raya.pack(side="bottom", fill="x")
            for w in (f, lab):
                w.bind("<Button-1>", lambda e, k=k: self.ver(k))
            self.tabs[k] = (lab, raya)

        self.btn_tema = self.p(tk.Label(cab, font=(self.f_ico, -self.px(16)), cursor="hand2", width=3,
                                        highlightthickness=1), bg="fondo", fg="texto", highlightbackground="linea")
        self.btn_tema.pack(side="right", padx=(self.px(14), self.px(20)), ipady=self.px(6))
        self.btn_tema.bind("<Button-1>", lambda e: self.cambiar_tema())
        self.btn_panel = self.p(tk.Label(cab, text="\uE73F", font=(self.f_ico, -self.px(16)), cursor="hand2", width=3,
                                         highlightthickness=1), bg="fondo", fg="texto", highlightbackground="linea")
        self.btn_panel.bind("<Button-1>", lambda e: self.ir_al_panel())
        self.lbl_estado = tk.Label(cab, font=self.fuente(14))
        self.lbl_estado.pack(side="right")
        self.p(tk.Frame(self, height=1), bg="linea").pack(fill="x")

        def repintar_cabecera():
            for k, (lab, raya) in self.tabs.items():
                activo = k == self.pagina
                lab.configure(bg=self.t["fondo"], fg=self.t["texto"] if activo else self.t["suave"])
                raya.configure(bg=self.t["acento"] if activo else self.t["fondo"])
            self.btn_tema.configure(text="" if self.tema == "oscuro" else "")
            txt, rol = self._estado
            self.lbl_estado.configure(text=f"●  {T(txt)}", bg=self.t["fondo"], fg=self.t[rol])
            self.lbl_marca.configure(text=NOMBRE.upper() if self.diseno == "launcher" else NOMBRE)
            if self.diseno == "panel":
                self.btn_panel.pack(side="right", padx=(self.px(10), 0), ipady=self.px(6), before=self.lbl_estado)
            else:
                self.btn_panel.pack_forget()
        self._extras.append(repintar_cabecera)
        self.repintar_cabecera = repintar_cabecera

    def poner_estado(self, texto, rol="aviso"):
        self._estado = (texto, rol)
        self.repintar_cabecera()
        self.repintar_panel()

    def armar_modos(self, padre):
        riel = self.p(tk.Frame(padre, width=self.px(240)), bg="panel")
        riel.pack(side="left", fill="y")
        riel.pack_propagate(False)
        self.riel = riel
        self.riel_linea = self.p(tk.Frame(padre, width=1), bg="linea")
        self.riel_linea.pack(side="left", fill="y")
        self.etiqueta(riel, "Modos", 13, "bold", rol="suave").pack(fill="x", padx=self.px(20), pady=(self.px(16), self.px(6)))
        self.items_modo = {}
        items = [(k, tit, sub, ico) for k, tit, sub, ico, _ in MODOS] + [
            ("texto", "Traductor de texto", "Escribís y se traduce", "")]
        for k, tit, sub, ico in items:
            f = tk.Frame(riel, cursor="hand2")
            f.pack(fill="x", padx=self.px(12), pady=self.px(3))
            cuadro = tk.Label(f, text=ico, font=(self.f_ico, -self.px(18)), width=3, cursor="hand2")
            cuadro.pack(side="left", padx=self.px(10), pady=self.px(10), ipady=self.px(6))
            txt = tk.Frame(f, cursor="hand2")
            txt.pack(side="left", fill="x")
            a = self.por_idioma(tk.Label(txt, font=self.fuente(15, "bold"), anchor="w", cursor="hand2"), tit)
            b = self.por_idioma(tk.Label(txt, font=self.fuente(13), anchor="w", cursor="hand2"), sub)
            a.pack(fill="x")
            b.pack(fill="x")
            for w in (f, cuadro, txt, a, b):
                w.bind("<Button-1>", lambda e, k=k: self.elegir_modo(k))
            self.items_modo[k] = (f, cuadro, txt, a, b)

        def repintar_modos():
            elegido = "texto" if self.pagina == "texto" else self.modo
            for k, (f, cuadro, txt, a, b) in self.items_modo.items():
                on = k == elegido
                bg = self.t["sel"] if on else self.t["panel"]
                for w in (f, txt, a, b):
                    w.configure(bg=bg)
                a.configure(fg=self.t["texto"])
                b.configure(fg=self.t["suave"])
                cuadro.configure(bg=self.t["acento"] if on else self.t["campo"], fg=self.t["sobre"] if on else self.t["texto"])
        self._extras.append(repintar_modos)
        self.repintar_modos = repintar_modos

    def ver(self, k):
        self.pagina = k
        for f in self.paginas.values():
            f.pack_forget()
        self.paginas["inicio2" if (k == "inicio" and self.diseno == "tarjetas") else k].pack(fill="both", expand=True)
        self.repintar_cabecera()
        self.repintar_modos()

    def elegir_modo(self, k):
        if k == "texto":
            self.ver("texto")
            return
        cambio = k != self.modo
        self.modo = k
        if self.pagina != "inicio":
            self.ver("inicio")
        self.repintar_modos()
        self.dibujar_arte()
        if cambio and self.dirs:  # si estaba traduciendo, sigue con el modo nuevo
            self.detener_todo()
            self.iniciar_modo()
        self.guardar()

    # ------------------------------------------------------------ inicio
    def armar_inicio(self, pag):
        der = self.p(tk.Frame(pag, width=self.px(300)), bg="fondo")
        der.pack(side="right", fill="y")
        der.pack_propagate(False)
        centro = self.p(tk.Frame(pag), bg="fondo")
        centro.pack(side="left", fill="both", expand=True, padx=self.px(20), pady=self.px(20))

        self.arte = self.p(tk.Canvas(centro, highlightthickness=0), bg="fondo")
        self.arte.pack(fill="both", expand=True)
        self.arte.bind("<Configure>", lambda e: self.dibujar_arte())
        self._extras.append(self.dibujar_arte)

        barra = self.tarjeta(centro, height=self.px(88))
        barra.pack(fill="x", pady=(self.px(16), 0))
        barra.pack_propagate(False)
        self.btn_iniciar = self.p(tk.Canvas(barra, width=self.px(210), height=self.px(64), highlightthickness=0,
                                            cursor="hand2"), bg="panel")
        self.btn_iniciar.grid(row=0, column=0, rowspan=2, padx=self.px(12), pady=self.px(12))
        self.btn_iniciar.bind("<Button-1>", lambda e: self.iniciar_o_detener())
        self.btn_iniciar.bind("<Enter>", lambda e: self.dibujar_boton(True))
        self.btn_iniciar.bind("<Leave>", lambda e: self.dibujar_boton(False))
        self._extras.append(self.dibujar_boton)
        barra.columnconfigure(1, weight=3)
        barra.columnconfigure(2, weight=2)
        for col, (txt, clave, valores, var) in enumerate((("La reunión es en", "idioma", None, None),
                                                          ("Voz en {n}", "voz_en", list(self.voces()), self.voz_en)), 1):
            self.por_idioma(self.etiqueta(barra, "", 12, rol="suave"), txt).grid(row=0, column=col, sticky="sw",
                                                                                padx=(0, self.px(12)))
            cb = self.selector_idioma(barra, 8) if clave == "idioma" else self.combo(barra, clave, valores, var, 8)
            cb.grid(row=1, column=col, sticky="new", padx=(0, self.px(12)))
            if clave == "voz_en":
                cb.bind("<<ComboboxSelected>>", lambda e: self.aplicar_voces())
        barra.rowconfigure((0, 1), weight=1)

        # columna derecha: lo último que se dijo + estado
        ult = self.tarjeta(der)
        ult.pack(fill="x", padx=(0, self.px(20)), pady=(self.px(20), self.px(16)))
        cont = self.p(tk.Frame(ult), bg="panel")
        cont.pack(fill="x", padx=self.px(18), pady=self.px(16))
        self.p(self.por_idioma(tk.Label(cont, font=self.titular(22), anchor="w"), "Lo último que se dijo"), bg="panel",
               fg="texto").pack(fill="x", pady=(0, self.px(8)))
        self.ult_quien = self.por_idioma(self.etiqueta(cont, "", 13, "bold", rol="oro"),
                                         lambda: T(self._ultimo[0]) if self._ultimo else T("Todavía nada"))
        self.ult_quien.pack(fill="x")
        self.ult_trad = self.por_idioma(self.etiqueta(cont, "", 19, "bold", wraplength=self.px(240)), lambda: (
            self._ultimo[1] if self._ultimo else T("Cuando arranques, acá vas a ver la última frase traducida.")))
        self.ult_trad.pack(fill="x", pady=(self.px(2), 0))
        self.ult_orig = self.etiqueta(cont, "", 13, rol="suave", wraplength=self.px(240))
        self.ult_orig.pack(fill="x", pady=(self.px(4), 0))
        self.p(tk.Frame(cont, height=1), bg="linea").pack(fill="x", pady=self.px(12))
        self._previo = None
        self.ult_prev = self.por_idioma(self.etiqueta(cont, "", 13, rol="suave", wraplength=self.px(240)), lambda: (
            f"{T(self._previo[0])}: {self._previo[1]}" if self._previo else ""))
        self.ult_prev.pack(fill="x")

        est = self.tarjeta(der)
        est.pack(fill="x", padx=(0, self.px(20)))
        cont = self.p(tk.Frame(est), bg="panel")
        cont.pack(fill="x", padx=self.px(18), pady=self.px(16))
        self.p(self.por_idioma(tk.Label(cont, font=self.titular(22), anchor="w"), "Estado"), bg="panel",
               fg="texto").pack(fill="x", pady=(0, self.px(6)))
        self.filas_estado = {}
        for k in ("sal", "ent", "gpu", "cable"):
            f = self.p(tk.Frame(cont), bg="panel")
            f.pack(fill="x", pady=self.px(4))
            marca = tk.Label(f, font=self.fuente(14, "bold"), width=2, anchor="w")
            marca.pack(side="left", anchor="n")
            txt = self.p(tk.Frame(f), bg="panel")
            txt.pack(side="left", fill="x")
            a = self.etiqueta(txt, "", 14, "bold")
            a.pack(fill="x")
            b = self.etiqueta(txt, "", 12, rol="suave", wraplength=self.px(220))
            b.pack(fill="x")
            self.filas_estado[k] = (marca, a, b)
        self.demoras = {"sal": None, "ent": None}
        self._extras.append(self.repintar_estado)

    def repintar_estado(self):
        t = self.t
        filas = {}
        for k, nombre, activo_txt in (("sal", T("Hablo"), self.f("Te escuchan en {n}")),
                                      ("ent", T("Escucho"), self.f("Te llega en {mi}"))):
            on = k in self.dirs
            dem = self.demoras.get(k)
            sub = (activo_txt + (T(", tardó {s} s").format(s=textos.numero(dem)) if dem else "")) if on else T("Detenido")
            filas[k] = ("●", f"{nombre}", sub, "ok" if on else "suave")
        if not hasattr(self, "_gpu"):
            self._gpu = hay_gpu()
        gpu = self._gpu
        filas["gpu"] = ("✓" if gpu else "•", T("Placa de video" if gpu else "Sin placa de video"),
                        T("Traduce en poco más de un segundo" if gpu else "Usa el procesador: anda, pero más lento"),
                        "ok" if gpu else "aviso")
        cable = any("cable" in n.lower() for _, n in self.outs)
        filas["cable"] = ("✓" if cable else "✗", T("Cable virtual conectado" if cable else "Falta el cable virtual"),
                          T("La reunión escucha tu voz traducida" if cable else "Instalalo con el instalador para que te escuchen"),
                          "ok" if cable else "error")
        for k, (marca, a, b) in self.filas_estado.items():
            m, ta, tb, rol = filas[k]
            marca.configure(text=m, bg=t["panel"], fg=t[rol])
            a.configure(text=ta)
            b.configure(text=tb)

    def dibujar_arte(self):
        cv, t = self.arte, self.t
        cv.delete("all")
        w, h = cv.winfo_width(), cv.winfo_height()
        if w < 50 or h < 50:
            return
        r = self.px(12)
        self.degradado(cv, 0, 0, w, h, r, t["arte1"], t["arte2"])
        cx, cy, rad = w - self.px(110), self.px(130), self.px(190)
        base = mezclar(t["arte1"], t["arte2"], cy / h)
        for i in range(40, 0, -1):
            rr = rad * i / 40
            f = (1 - i / 40) ** 1.3 * 0.55
            cv.create_oval(cx - rr, cy - rr, cx + rr, cy + rr, fill=mezclar(base, t["acento"], f), outline="")
        self.esquinas(cv, 0, 0, w, h, r, t["fondo"])
        s = min(1.0, (w / self.k - 30) / 560)
        X = lambda n: self.px(n * s)  # noqa: E731
        lw = max(2, self.px(4))
        self.redondo(cv, X(56), X(56), X(286), X(196), X(40), outline=t["oro"], width=lw, fill="")
        cv.create_line(X(92), X(194), X(84), X(222), X(116), X(196), fill=t["oro"], width=lw, joinstyle="round")
        hola = IDIOMAS[self.mi][3]
        cv.create_text((X(56) + X(286)) / 2, (X(56) + X(196)) / 2, text=hola, fill=t["oro"],
                       font=self.titular(60 * s if hola.isascii() else 60 * s * min(1.0, 3.2 / len(hola))))
        self.redondo(cv, X(300), X(128), X(550), X(268), X(40), fill=t["acento"], outline="")
        cv.create_polygon(X(498), X(262), X(530), X(262), X(522), X(292), fill=t["acento"], outline="")
        saludo = IDIOMAS[self.idioma][3]
        tam = 60 * s if saludo.isascii() else 60 * s * min(1.0, 3.2 / len(saludo))
        cv.create_text((X(300) + X(550)) / 2, (X(128) + X(268)) / 2, text=saludo, fill=t["sobre"],
                       font=self.titular(tam))
        titulo = T(next(m[1] for m in MODOS if m[0] == self.modo))
        d = cv.create_text(self.px(28), h - self.px(26), anchor="sw", text=self.f(DESCRIPCION[self.modo]), fill=t["suave"],
                           width=min(self.px(520), w - self.px(56)), font=self.fuente(15))
        arriba = cv.bbox(d)[1]
        cv.create_text(self.px(28), arriba - self.px(6), anchor="sw", text=titulo, fill=t["texto"],
                       font=self.titular(58))

    def dibujar_boton(self, encima=None):
        if encima is not None:
            self._encima = encima
        cv, t = self.btn_iniciar, self.t
        cv.delete("all")
        w, h, r = self.px(210), self.px(64), self.px(8)
        if not self.motores:
            self.redondo(cv, 0, 0, w, h, r, fill=t["apagado"], outline="")
            txt, color = "CARGANDO…", t["suave"]
        elif self.dirs:
            self.redondo(cv, 0, 0, w, h, r, fill=t["apagado"], outline="")
            txt, color = "DETENER", t["texto"]
        else:
            c1, c2 = mezclar(t["acento"], "#ffffff", 0.06), t["acento2"]
            if getattr(self, "_encima", False):
                c1, c2 = mezclar(c1, "#ffffff", 0.12), mezclar(c2, "#ffffff", 0.12)
            self.degradado(cv, 0, 0, w, h, r, c1, c2)
            self.esquinas(cv, 0, 0, w, h, r, t["panel"])
            txt, color = "INICIAR", t["sobre"]
        cv.create_text(w / 2, h / 2, text=T(txt), fill=color, font=self.titular(30))

    # ------------------------------------------------------------ dibujos suaves (con PIL, bordes sin serrucho)
    def imagen(self, cv, w, h, r, c1, c2=None):
        """Rectángulo redondeado (o círculo si r = w/2), liso o con degradé en diagonal. Queda guardado en el canvas."""
        import numpy as np
        from PIL import Image, ImageDraw, ImageTk
        w, h, r = max(1, int(w)), max(1, int(h)), int(r)
        if c2 is None:
            base = Image.new("RGB", (w, h), c1)
        else:
            a = np.array([int(c1[i:i + 2], 16) for i in (1, 3, 5)], float)
            b = np.array([int(c2[i:i + 2], 16) for i in (1, 3, 5)], float)
            yy, xx = np.mgrid[0:h, 0:w]
            f = ((xx / max(w - 1, 1) + yy / max(h - 1, 1)) / 2)[..., None]
            base = Image.fromarray((a + (b - a) * f).astype(np.uint8), "RGB")
        S = 4
        m = Image.new("L", (w * S, h * S), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=r * S, fill=255)
        base.putalpha(m.resize((w, h), Image.LANCZOS))
        foto = ImageTk.PhotoImage(base, master=self)
        cv._fotos.append(foto)
        return foto

    def lienzo(self, padre, **kw):
        cv = tk.Canvas(padre, highlightthickness=0, bd=0, **kw)
        cv._fotos = []
        return cv

    def limpiar_lienzo(self, cv):
        cv.delete("all")
        cv._fotos = []

    def recortar(self, texto, fuente, ancho):
        f = fuente if isinstance(fuente, tkfont.Font) else tkfont.Font(self, font=fuente)
        if f.measure(texto) <= ancho:
            return texto
        while texto and f.measure(texto + "…") > ancho:
            texto = texto[:-1]
        return texto.rstrip() + "…"

    def separacion(self, i, n, gap):
        """Márgenes para que n columnas iguales queden separadas por gap y todas del mismo ancho."""
        pierde = gap * (n - 1) / n
        izq = gap * i - pierde * i
        return (self.px(izq), self.px(pierde - izq))

    def icono_play(self, cv, cx, cy, tam, color, pausa=False, tags=()):
        """Play (triángulo) o pausa (dos barras), rellenos."""
        P = self.px
        if pausa:
            a, h, g = tam * 0.26, tam * 0.78, tam * 0.2
            for x in (cx - g / 2 - a, cx + g / 2):
                self.redondo(cv, x, cy - h / 2, x + a, cy + h / 2, max(1, P(1.5)), fill=color, outline="", tags=tags)
        else:
            h = tam * 0.82
            cv.create_polygon(cx - h * 0.36, cy - h / 2, cx - h * 0.36, cy + h / 2, cx + h * 0.5, cy, fill=color,
                              outline=color, joinstyle="round", width=max(1, P(1.5)), tags=tags)

    def actualizar_ui(self):
        """Refresca todo lo que depende de si está traduciendo, del estado y de la última frase."""
        for f in (self.repintar_estado, self.dibujar_boton, self.repintar_tarjetas, self.repintar_panel):
            try:
                f()
            except tk.TclError:
                pass

    def alternar_dir(self, clave):
        """Prende o apaga una sola dirección (Hablo o Escucho) desde Ida y vuelta o el panel."""
        if not self.motores:
            return
        self.alternar(clave)
        self.actualizar_ui()

    # ------------------------------------------------------------ diseño elegido
    def aplicar_diseno(self, k, inicio=False):
        self.diseno = k
        fam, peso = self._familia_titulos()
        for f in self._letras.values():
            f.configure(family=fam, weight=peso)
        if k == "tarjetas":
            self.riel.pack_forget()
            self.riel_linea.pack_forget()
        elif not self.riel.winfo_manager():
            self.riel.pack(side="left", fill="y", before=self.contenido)
            self.riel_linea.pack(side="left", fill="y", before=self.contenido)
        self.aplicar_tema()
        self.ver(self.pagina if not inicio else "inicio")
        if k == "panel":
            if inicio:
                self.withdraw()
                self.after(80, self.ir_al_panel)
            else:
                self.ir_al_panel()
        else:
            if self.panel is not None:
                self.panel.withdraw()
            self.ocultar_subtitulo()
            if not inicio:
                self.deiconify()
        if not inicio:
            self.guardar()

    def armar_selector_diseno(self, caja):
        tj = self.tarjeta(caja)
        tj.pack(fill="x", pady=(0, self.px(14)))
        cont = self.p(tk.Frame(tj), bg="panel")
        cont.pack(fill="x", padx=self.px(18), pady=self.px(14))
        self.p(self.por_idioma(tk.Label(cont, font=self.titular(22), anchor="w"), "Diseño"), bg="panel",
               fg="texto").pack(fill="x")
        self.etiqueta(cont, "Elegí cómo querés verlo. Funciona igual en los tres.", 13, rol="suave").pack(
            fill="x", pady=(0, self.px(10)))
        fila = self.p(tk.Frame(cont), bg="panel")
        fila.pack(fill="x")
        fila.columnconfigure((0, 1, 2), weight=1, uniform="d")
        self.opciones_diseno = {}
        for i, (k, nombre, desc, muestra) in enumerate(DISENOS):
            op = tk.Frame(fila, highlightthickness=2, cursor="hand2")
            op.grid(row=0, column=i, sticky="nsew", padx=self.separacion(i, 3, 12))
            cv = self.lienzo(op, width=self.px(44), height=self.px(44), cursor="hand2")
            cv.pack(side="left", padx=self.px(12), pady=self.px(12), anchor="n")
            txt = tk.Frame(op, cursor="hand2")
            txt.pack(side="left", fill="both", expand=True, pady=self.px(10), padx=(0, self.px(10)))
            a = self.por_idioma(tk.Label(txt, font=self.fuente(15, "bold"), anchor="w", cursor="hand2"), nombre)
            b = self.por_idioma(tk.Label(txt, font=self.fuente(12), anchor="w", justify="left", cursor="hand2",
                                         wraplength=self.px(250)), desc)
            a.pack(fill="x")
            b.pack(fill="x")
            for w in (op, cv, txt, a, b):
                w.bind("<Button-1>", lambda e, k=k: self.aplicar_diseno(k) if k != self.diseno else None)
            self.opciones_diseno[k] = (op, cv, txt, a, b, muestra)

        def repintar_opciones():
            t = self.t
            for k, (op, cv, txt, a, b, (c0, c1, c2)) in self.opciones_diseno.items():
                on = k == self.diseno
                bg = t["sel"] if on else t["panel"]
                op.configure(bg=bg, highlightbackground=t["acento"] if on else t["linea"],
                             highlightcolor=t["acento"] if on else t["linea"])
                for w in (txt, a, b):
                    w.configure(bg=bg)
                a.configure(fg=t["texto"])
                b.configure(fg=t["suave"])
                self.limpiar_lienzo(cv)
                cv.configure(bg=bg)
                P = self.px
                cv.create_image(0, 0, anchor="nw", image=self.imagen(cv, P(44), P(44), P(10), c0))
                cv.create_image(P(8), P(10), anchor="nw", image=self.imagen(cv, P(20), P(14), P(4), c1))
                cv.create_image(P(16), P(22), anchor="nw", image=self.imagen(cv, P(20), P(14), P(4), c2))
        self._extras.append(repintar_opciones)

    # ------------------------------------------------------------ Ida y vuelta: inicio con tarjetas
    TARJETAS_INICIO = [
        ("vivo", "Reunión en vivo", "Hablás y escuchás, cada uno en su idioma", "{MS} ⇄ {S}", "#ff4f6d", "#ff9a4f", ""),
        ("escuchar", "Solo escuchar", "Lo que dicen en {n}, en tus auriculares", "{S} → {MS}", "#2f8cff", "#36d1dc", ""),
        ("hablar", "Solo hablar", "Te escuchan en {n} con una voz natural", "{MS} → {S}", "#ff8a2e", "#ffc23d", ""),
        ("texto", "Escribir", "Escribís, se traduce y lo decís en la reunión", "Texto", "#2fbf9a", "#2f8cff", ""),
    ]
    ACCESOS = [
        ("charla", "Lo que se dijo hoy", "#ffb02e", "#ff6a3d", ""),
        ("voces", "Probar voces", "#36d1dc", "#4fd1a5", ""),
        ("ajustes", "Micrófono y auriculares", "#ff6a5c", "#ff4f9a", ""),
    ]

    def armar_inicio_tarjetas(self, pag):
        caja = self.p(tk.Frame(pag), bg="fondo")
        caja.pack(fill="both", expand=True, padx=self.px(28), pady=(self.px(20), self.px(22)))
        hora = time.localtime().tm_hour
        saludo = "Buen día" if 5 <= hora < 13 else ("Buenas tardes" if hora < 20 else "Buenas noches")
        self.p(self.por_idioma(tk.Label(caja, font=self.titular(30), anchor="w"),
                               lambda: T("{saludo}, ¿arrancamos?").format(saludo=T(saludo))), bg="fondo",
               fg="texto").pack(fill="x")

        accesos = self.p(tk.Frame(caja), bg="fondo")
        accesos.pack(fill="x", pady=(self.px(16), 0))
        accesos.columnconfigure((0, 1, 2), weight=1, uniform="a")
        self.lienzos_accesos = []
        for i, (k, txt, c1, c2, ico) in enumerate(self.ACCESOS):
            cv = self.lienzo(accesos, height=self.px(60), cursor="hand2")
            cv.grid(row=0, column=i, sticky="ew", padx=self.separacion(i, 3, 12))
            cv.bind("<Button-1>", lambda e, k=k: self.ver(k))
            cv.bind("<Configure>", lambda e: self.repintar_tarjetas())
            self.lienzos_accesos.append((cv, txt, c1, c2, ico))

        titular = self.p(tk.Frame(caja), bg="fondo")
        titular.pack(fill="x", pady=(self.px(22), self.px(12)))
        self.p(self.por_idioma(tk.Label(titular, font=self.titular(22), anchor="w"), "Empezá con un toque"), bg="fondo",
               fg="texto").pack(side="left")
        self.selector_idioma(titular, 10).pack(side="right")
        self.etiqueta(titular, "La reunión es en", 14, rol="suave", fondo="fondo").pack(side="right", padx=(0, self.px(10)))
        self.selector_mi(titular, 10).pack(side="right", padx=(0, self.px(24)))
        self.etiqueta(titular, "Yo hablo en", 14, rol="suave", fondo="fondo").pack(side="right", padx=(0, self.px(10)))
        fila = self.p(tk.Frame(caja), bg="fondo")
        fila.pack(fill="x")
        fila.columnconfigure((0, 1, 2, 3), weight=1, uniform="c")
        self.lienzos_tarjetas = []
        for i, datos in enumerate(self.TARJETAS_INICIO):
            cv = self.lienzo(fila, height=self.px(228), cursor="hand2")
            cv.grid(row=0, column=i, sticky="ew", padx=self.separacion(i, 4, 16))
            cv.bind("<Button-1>", lambda e, k=datos[0]: self.tocar_tarjeta(k))
            cv.bind("<Configure>", lambda e: self.repintar_tarjetas())
            self.lienzos_tarjetas.append((cv, datos))

        self.franja = self.lienzo(caja, height=self.px(104))
        self.franja.pack(side="bottom", fill="x")
        self.franja.bind("<Configure>", lambda e: self.repintar_tarjetas())
        self._extras.append(self.repintar_tarjetas)

    def tocar_tarjeta(self, k):
        if k == "texto":
            self.ver("texto")
            return
        if not self.motores:
            return
        if self.dirs and self.modo == k:
            self.detener_todo()
        else:
            self.elegir_modo(k)
            if not self.dirs:
                self.iniciar_modo()
        self.actualizar_ui()

    def repintar_tarjetas(self):
        if self.diseno != "tarjetas" or not hasattr(self, "franja"):
            return
        t, P = self.t, self.px
        for cv, txt, c1, c2, ico in self.lienzos_accesos:
            w = cv.winfo_width()
            if w < 20:
                continue
            self.limpiar_lienzo(cv)
            cv.configure(bg=t["fondo"])
            cv.create_image(0, 0, anchor="nw", image=self.imagen(cv, w, P(60), P(8), t["tile"]))
            cv.create_image(0, 0, anchor="nw", image=self.imagen(cv, P(60), P(60), P(8), c1, c2))
            cv.create_text(P(30), P(30), text=ico, fill="#ffffff", font=(self.f_ico, -P(22)))
            f = self.fuente(15, "bold")
            cv.create_text(P(76), P(30), anchor="w", text=self.recortar(T(txt), f, w - P(88)), fill=t["texto"], font=f)

        activo = self.modo if self.dirs else None
        for cv, (k, txt, sub, par, c1, c2, ico) in self.lienzos_tarjetas:
            w = cv.winfo_width()
            if w < 40:
                continue
            on = k == activo
            self.limpiar_lienzo(cv)
            cv.configure(bg=t["fondo"])
            cv.create_image(0, 0, anchor="nw", image=self.imagen(cv, w, P(228), P(12), t["campo"] if on else t["panel"]))
            alto_tapa = P(124)
            cv.create_image(P(14), P(14), anchor="nw", image=self.imagen(cv, w - P(28), alto_tapa, P(8), c1, c2))
            cv.create_text(P(30), P(30), anchor="nw", text=ico, fill="#ffffff", font=(self.f_ico, -P(30)))
            cv.create_text(P(30), P(14) + alto_tapa - P(12), anchor="sw", text=self.f(par), fill="#ffffff",
                           font=self.titular(28))
            d = P(48)
            x0, y0 = w - P(24) - d, P(14) + alto_tapa - d // 2
            cv.create_image(x0, y0, anchor="nw", image=self.imagen(cv, d, d, d // 2, "#ffffff" if on else "#141416"))
            if k == "texto":
                cv.create_text(x0 + d / 2, y0 + d / 2, text=ico, fill="#ffffff", font=(self.f_ico, -P(18)))
            else:
                self.icono_play(cv, x0 + d / 2, y0 + d / 2, P(20), "#141416" if on else "#ffffff", pausa=on)
            ft = self.fuente(16, "bold")
            cv.create_text(P(14), P(14) + alto_tapa + P(16), anchor="nw", text=self.recortar(T(txt), ft, w - P(28)),
                           fill=t["texto"], font=ft)
            cv.create_text(P(14), P(14) + alto_tapa + P(42), anchor="nw", text=self.f(sub), fill=t["suave"],
                           font=self.fuente(13), width=w - P(28))

        # franja de abajo: lo que se está traduciendo
        cv = self.franja
        w, h = cv.winfo_width(), P(104)
        if w < 100:
            return
        self.limpiar_lienzo(cv)
        cv.configure(bg=t["fondo"])
        cv.create_image(0, 0, anchor="nw", image=self.imagen(cv, w, h, P(14), t["tile"]))
        cv.create_image(P(18), P(18), anchor="nw", image=self.imagen(cv, P(68), P(68), P(8), "#ff4f6d", "#ff9a4f"))
        for i, alto in enumerate((14, 26, 10, 20) if self.dirs else (6, 6, 6, 6)):
            x = P(18) + P(17) + i * P(10)
            cv.create_rectangle(x, P(86) - P(18) - P(alto), x + P(5), P(86) - P(18), fill="#ffffff", outline="")
        # botones de la derecha (de derecha a izquierda)
        d = P(52)
        xp = w - P(18) - d
        cv.create_image(xp, (h - d) // 2, anchor="nw", image=self.imagen(cv, d, d, d // 2, t["texto"]))
        cv.create_rectangle(xp, (h - d) // 2, xp + d, (h + d) // 2, fill="", outline="", tags=("play",))
        self.icono_play(cv, xp + d / 2, h / 2, P(22), t["fondo"], pausa=bool(self.dirs), tags=("play",))
        cv.tag_bind("play", "<Button-1>", lambda e: self.iniciar_o_detener())
        x = xp - P(14)
        fp = self.fuente(14, "bold")
        for clave, nombre in (("ent", T("Escucho")), ("sal", T("Hablo"))):
            on = clave in self.dirs
            ancho = tkfont.Font(self, font=fp).measure(nombre) + P(34)
            x -= ancho
            tag = f"pill_{clave}"
            if on:
                cv.create_image(x, h / 2 - P(20), anchor="nw", image=self.imagen(cv, ancho, P(40), P(20), t["texto"]),
                                tags=(tag,))
            else:
                self.redondo(cv, x, h / 2 - P(20), x + ancho, h / 2 + P(20), P(20), fill=t["tile"], outline=t["linea"],
                             width=max(1, P(1)), tags=(tag,))
            cv.create_text(x + ancho / 2, h / 2, text=nombre, fill=t["fondo"] if on else t["suave"], font=fp, tags=(tag,))
            cv.tag_bind(tag, "<Button-1>", lambda e, c=clave: self.alternar_dir(c))
            x -= P(10)
        for tag in ("play", "pill_ent", "pill_sal"):
            cv.tag_bind(tag, "<Enter>", lambda e: cv.configure(cursor="hand2"))
            cv.tag_bind(tag, "<Leave>", lambda e: cv.configure(cursor=""))
        ancho_txt = x - P(104) - P(10)
        if self._ultimo:
            quien, trad = self._ultimo
            orig = self.ult_orig.cget("text")
            arriba = T(quien) + (T(", traduciendo ahora") if self.dirs else "")
        else:
            arriba, trad, orig = T("Traduciendo ahora" if self.dirs else "Todavía no arrancaste"), \
                T("Te escucho, hablá cuando quieras." if self.dirs else "Tocá una tarjeta para empezar."), ""
        f1, f2 = self.fuente(13), self.fuente(21, "bold")
        cv.create_text(P(104), P(22), anchor="nw", text=self.recortar(arriba, f1, ancho_txt), fill=t["suave"], font=f1)
        cv.create_text(P(104), P(42), anchor="nw", text=self.recortar(trad, f2, ancho_txt), fill=t["texto"], font=f2)
        cv.create_text(P(104), P(72), anchor="nw", text=self.recortar(orig, f1, ancho_txt), fill=t["suave"], font=f1)

    # ------------------------------------------------------------ Panel sobre la reunión
    def area_de_trabajo(self):
        try:
            from ctypes import wintypes
            r = wintypes.RECT()
            ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0)
            return r.left, r.top, r.right, r.bottom
        except Exception:  # noqa: BLE001
            return 0, 0, self.winfo_screenwidth(), self.winfo_screenheight()

    def _esquinas_redondas(self, ventana):
        try:
            hwnd = ctypes.windll.user32.GetParent(ventana.winfo_id()) or ventana.winfo_id()
            v = ctypes.c_int(2)
            ctypes.windll.dwmapi.DwmSetWindowAttribute(hwnd, 33, ctypes.byref(v), ctypes.sizeof(v))
        except Exception:  # noqa: BLE001
            pass

    def armar_panel(self):
        P = self.px
        pn = tk.Toplevel(self)
        pn.withdraw()
        pn.overrideredirect(True)
        pn.attributes("-topmost", True)
        pn.title(NOMBRE)
        self.panel = pn
        caja = self.p(tk.Frame(pn, highlightthickness=1), bg="panel", highlightbackground="linea",
                      highlightcolor="linea")
        caja.pack(fill="both", expand=True)
        cont = self.p(tk.Frame(caja), bg="panel")
        cont.pack(fill="both", expand=True, padx=P(16), pady=P(14))

        cab = self.p(tk.Frame(cont, cursor="fleur"), bg="panel")
        cab.pack(fill="x")
        botones = []
        for ico, accion, ayuda in (("", self.cerrar, "Cerrar"),
                                   ("", self.abrir_ventana, "Abrir la ventana completa"),
                                   (None, self.cambiar_tema, "Modo claro u oscuro")):
            b = self.p(tk.Label(cab, text=ico or "", font=(self.f_ico, -P(13)), width=3, cursor="hand2"),
                       bg="panel", fg="suave")
            b.pack(side="right", ipady=P(5))
            b.bind("<Button-1>", lambda e, a=accion: a())
            b.bind("<Enter>", lambda e, b=b: b.configure(bg=self.t["campo"], fg=self.t["texto"]))
            b.bind("<Leave>", lambda e, b=b: b.configure(bg=self.t["panel"], fg=self.t["suave"]))
            botones.append(b)
        logo = self.p(tk.Canvas(cab, width=P(28), height=P(28), highlightthickness=0, cursor="fleur"), bg="panel")
        logo.pack(side="left", padx=(0, P(8)))
        marca = self.p(tk.Label(cab, text=NOMBRE, font=self.titular(17), cursor="fleur"), bg="panel", fg="texto")
        marca.pack(side="left", fill="x", expand=True, anchor="w")
        self.pn_btn_tema = botones[2]

        def arrastrar_inicio(e):
            self._arrastre = (e.x_root - pn.winfo_x(), e.y_root - pn.winfo_y())

        def arrastrar(e):
            dx, dy = self._arrastre
            pn.geometry(f"+{e.x_root - dx}+{e.y_root - dy}")
        for w in (cab, logo, marca):
            w.bind("<ButtonPress-1>", arrastrar_inicio)
            w.bind("<B1-Motion>", arrastrar)

        linea_estado = self.p(tk.Frame(cont), bg="panel")
        linea_estado.pack(fill="x", pady=(P(4), P(12)))
        self.pn_estado = self.etiqueta(linea_estado, "", 12)
        self.pn_estado.pack(side="left")
        self.selector_idioma(linea_estado, 9).pack(side="right")

        fichas = self.p(tk.Frame(cont), bg="panel")
        fichas.pack(fill="x")
        fichas.columnconfigure((0, 1), weight=1, uniform="f")
        self.pn_fichas = {}
        for i, (clave, nombre, sub, ico) in enumerate((("sal", "Hablo", "Salís en {n}", ""),
                                                       ("ent", "Escucho", "Te llega en {mi}", ""))):
            cv = self.lienzo(fichas, height=P(92), cursor="hand2")
            cv.grid(row=0, column=i, sticky="ew", padx=self.separacion(i, 2, 10))
            cv.bind("<Button-1>", lambda e, c=clave: self.alternar_dir(c))
            cv.bind("<Configure>", lambda e: self.repintar_panel())
            self.pn_fichas[clave] = (cv, nombre, sub, ico)

        self.p(tk.Frame(cont, height=1), bg="linea").pack(fill="x", pady=P(14))
        self.pn_quien = self.etiqueta(cont, "", 12, "bold", rol="acento")
        self.pn_quien.pack(fill="x")
        self.pn_trad = self.etiqueta(cont, "", 16, "bold", wraplength=P(280))
        self.pn_trad.pack(fill="x", pady=(P(2), 0))
        self.pn_orig = self.etiqueta(cont, "", 12, rol="suave", wraplength=P(280))
        self.pn_orig.pack(fill="x", pady=(P(2), 0))

        fila = self.p(tk.Frame(cont), bg="panel")
        fila.pack(fill="x", pady=(P(14), 0))
        self.pn_entrada = tk.Entry(fila, font=self.fuente(14), relief="flat", bd=0, highlightthickness=1)
        self.p(self.pn_entrada, bg="campo", fg="texto", insertbackground="texto", highlightbackground="campo",
               highlightcolor="acento", selectbackground="acento")
        self.pn_entrada.pack(side="left", fill="x", expand=True, ipady=P(9), ipadx=P(8))
        self.pn_entrada.bind("<Return>", lambda e: self.decir_rapido())
        self.boton(fila, "Decirlo", self.decir_rapido, primario=True).pack(side="left", padx=(P(8), 0))
        self.pn_ayuda = self.por_idioma(self.etiqueta(cont, "", 12, rol="suave", wraplength=P(280)),
                                        "Escribí en {mi} y se dice en {n} en la reunión.")
        self.pn_ayuda.pack(fill="x", pady=(P(6), 0))

        self.p(tk.Frame(cont, height=1), bg="linea").pack(fill="x", pady=(P(12), P(8)))
        pie = self.p(tk.Frame(cont), bg="panel")
        pie.pack(fill="x")
        self.pn_pie_izq = self.etiqueta(pie, "Sin internet, todo en tu PC", 12, rol="suave")
        self.pn_pie_izq.pack(side="left")
        self.pn_pie_der = self.etiqueta(pie, "", 12, rol="suave")
        self.pn_pie_der.pack(side="right")

        def dibujar_logo_panel():
            logo.delete("all")
            self.redondo(logo, P(2), P(4), P(18), P(16), P(4), fill=self.t["texto"])
            logo.create_polygon(P(5), P(15), P(4), P(20), P(10), P(15), fill=self.t["texto"], outline="")
            self.redondo(logo, P(11), P(12), P(28), P(24), P(4), fill=self.t["acento"])
            logo.create_polygon(P(24), P(23), P(26), P(28), P(20), P(23), fill=self.t["acento"], outline="")
        self._extras.append(dibujar_logo_panel)
        self._extras.append(self.repintar_panel)
        self.aplicar_tema()
        pn.update_idletasks()
        l, t, r, b = self.area_de_trabajo()
        pn.geometry(f"{P(330)}x{pn.winfo_reqheight()}+{r - P(330) - P(24)}+{b - pn.winfo_reqheight() - P(24)}")

    def ir_al_panel(self):
        if self.panel is None:
            self.armar_panel()
        self.withdraw()
        self.panel.deiconify()
        self.panel.lift()
        self.after(30, lambda: self._esquinas_redondas(self.panel))
        self.repintar_panel()

    def abrir_ventana(self):
        if self.panel is not None:
            self.panel.withdraw()
        self.ocultar_subtitulo()
        self.deiconify()
        self.lift()
        self.focus_force()
        self.ver("inicio")

    def repintar_panel(self):
        if self.panel is None:
            return
        t, P = self.t, self.px
        txt, rol = self._estado
        self.pn_estado.configure(text=f"●  {T(txt)}", fg=t[rol])
        self.pn_btn_tema.configure(text="" if self.tema == "oscuro" else "")
        for clave, (cv, nombre, sub, ico) in self.pn_fichas.items():
            w = cv.winfo_width()
            if w < 20:
                continue
            on = clave in self.dirs
            self.limpiar_lienzo(cv)
            cv.configure(bg=t["panel"])
            if on:
                cv.create_image(0, 0, anchor="nw", image=self.imagen(cv, w, P(92), P(12), t["acento"]))
            else:
                self.redondo(cv, 1, 1, w - 1, P(92) - 1, P(12), fill=t["campo"], outline=t["linea"])
            color = t["sobre"] if on else t["texto"]
            cv.create_text(P(12), P(12), anchor="nw", text=ico, fill=color, font=(self.f_ico, -P(20)))
            cv.create_text(P(12), P(52), anchor="nw", text=T(nombre), fill=color, font=self.fuente(16, "bold"))
            f = self.fuente(12)
            cv.create_text(P(12), P(72), anchor="nw", text=self.recortar(self.f(sub), f, w - P(20)),
                           fill=color if on else t["suave"], font=f)
        if self._ultimo:
            quien, trad = self._ultimo
            self.pn_quien.configure(text=T(quien))
            self.pn_trad.configure(text=trad)
            self.pn_orig.configure(text=self.ult_orig.cget("text"))
        else:
            self.pn_quien.configure(text=T("Lo último que se dijo"))
            self.pn_trad.configure(text=T("Prendé Hablo o Escucho para empezar."))
            self.pn_orig.configure(text="")
        tardo = getattr(self, "_tardo", None)
        self.pn_pie_der.configure(text=T("Tardó {s} s").format(s=textos.numero(tardo)) if tardo else "")
        self.panel.update_idletasks()
        alto = self.panel.winfo_reqheight()
        if self.panel.winfo_height() != alto and self.panel.winfo_ismapped():
            self.panel.geometry(f"{self.panel.winfo_width()}x{alto}")

    def decir_rapido(self):
        texto = self.pn_entrada.get().strip()
        if not texto or not self.motores:
            return
        destinos = [self.idx("sal_out")] + ([self.idx("sal_mon")] if self.oirme.get() else [])
        destinos = [d for d in destinos if d is not None]
        if not destinos:
            self.pn_ayuda.configure(text=T("Elegí el cable de la reunión en Ajustes."))
            return
        self.aplicar_voces()
        self.pn_ayuda.configure(text=T("Traduciendo…"))
        self.pn_entrada.delete(0, "end")
        idioma, mi = self.idioma, self.mi

        def trabajo():
            try:
                ingles = self.motores["trad"].traducir(texto, mi, idioma)
                self.after(0, lambda: self.pn_ayuda.configure(text=T("Diciendo: {t}").format(t=ingles)))
                s = self.sint(idioma)
                audio = s.sintetizar(ingles)
                hilos = []
                for d in destinos:
                    def tocar(d=d):
                        sr = int(sd.query_devices(d)["default_samplerate"])
                        with sd.OutputStream(samplerate=sr, channels=1, device=d, dtype="float32") as o:
                            o.write(remuestrear(audio, s.sr, sr).reshape(-1, 1))
                    h = threading.Thread(target=tocar, daemon=True)
                    h.start()
                    hilos.append(h)
                for h in hilos:
                    h.join()
                self.after(0, lambda: self.pn_ayuda.configure(text=T("Dicho: {t}").format(t=ingles)))
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                self.after(0, lambda: self.pn_ayuda.configure(text=T("Error: {t}").format(t=T(msg))))
        threading.Thread(target=trabajo, daemon=True).start()

    # subtítulo grande abajo de la pantalla (solo con el panel): no se puede tocar, los clics pasan a la reunión
    def mostrar_subtitulo(self, quien, trad, orig):
        if self.diseno != "panel" or self.panel is None or not self.panel.winfo_ismapped():
            return
        P = self.px
        if self.subtitulo is None:
            sb = tk.Toplevel(self)
            sb.withdraw()
            sb.overrideredirect(True)
            sb.attributes("-topmost", True)
            sb.attributes("-alpha", 0.93)
            sb.configure(bg="#0b0e11")
            self.sb_quien = tk.Label(sb, font=self.fuente(13, "bold"), bg="#0b0e11")
            self.sb_quien.pack(pady=(P(14), 0))
            self.sb_trad = tk.Label(sb, font=self.fuente(26, "bold"), fg="#ffffff", bg="#0b0e11",
                                    wraplength=P(640), justify="center")
            self.sb_trad.pack(padx=P(24), pady=(P(2), P(2)))
            self.sb_orig = tk.Label(sb, font=self.fuente(14), fg="#c9d1d6", bg="#0b0e11", wraplength=P(640),
                                    justify="center")
            self.sb_orig.pack(padx=P(24), pady=(0, P(16)))
            self.subtitulo = sb
            sb.update_idletasks()
            try:  # que los clics pasen a la reunión y no le robe el foco
                hwnd = ctypes.windll.user32.GetParent(sb.winfo_id()) or sb.winfo_id()
                ex = ctypes.windll.user32.GetWindowLongW(hwnd, -20)
                ctypes.windll.user32.SetWindowLongW(hwnd, -20, ex | 0x80000 | 0x20 | 0x80 | 0x08000000)
            except Exception:  # noqa: BLE001
                pass
        self.sb_quien.configure(text=T(quien), fg=PANEL["oscuro"]["acento"])
        self.sb_trad.configure(text=trad)
        self.sb_orig.configure(text=orig)
        sb = self.subtitulo
        sb.update_idletasks()
        w, h = max(P(420), sb.winfo_reqwidth()), sb.winfo_reqheight()
        l, t, r, b = self.area_de_trabajo()
        sb.geometry(f"{w}x{h}+{(l + r - w) // 2}+{b - h - P(90)}")
        sb.deiconify()
        self.after(30, lambda: self._esquinas_redondas(sb))
        if self._sub_job:
            self.after_cancel(self._sub_job)
        self._sub_job = self.after(9000, self.ocultar_subtitulo)

    def ocultar_subtitulo(self):
        if self.subtitulo is not None:
            self.subtitulo.withdraw()
        self._sub_job = None

    # ------------------------------------------------------------ conversación
    def armar_charla(self, pag):
        caja = self.p(tk.Frame(pag), bg="fondo")
        caja.pack(fill="both", expand=True, padx=self.px(24), pady=self.px(20))
        arriba = self.p(tk.Frame(caja), bg="fondo")
        arriba.pack(fill="x", pady=(0, self.px(12)))
        self.p(self.por_idioma(tk.Label(arriba, font=self.titular(34)), "Conversación"), bg="fondo",
               fg="texto").pack(side="left")
        self.boton(arriba, "Borrar todo", self.borrar_log).pack(side="right")
        self.etiqueta(caja, "Lo que dijiste y lo que te dijeron, con su traducción.", 14, rol="suave",
                      fondo="fondo").pack(fill="x", pady=(0, self.px(12)))
        marco = self.tarjeta(caja)
        marco.pack(fill="both", expand=True)
        self.log = tk.Text(marco, wrap="word", font=self.fuente(15), relief="flat", bd=0, state="disabled",
                           padx=self.px(18), pady=self.px(14), highlightthickness=0)
        self.p(self.log, bg="panel", fg="texto", selectbackground="acento", insertbackground="texto")
        sb = ttk.Scrollbar(marco, command=self.log.yview)
        self.log.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.log.pack(fill="both", expand=True)

        def colores_log():
            t = self.t
            self.log.tag_configure("quien", foreground=t["oro"], font=self.fuente(13, "bold"))
            self.log.tag_configure("orig", foreground=t["suave"], font=self.fuente(14))
            self.log.tag_configure("trad", foreground=t["texto"], font=self.fuente(17, "bold"))
            self.log.tag_configure("tiempo", foreground=t["suave"], font=self.fuente(12))
        self._extras.append(colores_log)

    def borrar_log(self):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.configure(state="disabled")

    # ------------------------------------------------------------ traductor de texto
    def armar_texto(self, pag):
        caja = self.p(tk.Frame(pag), bg="fondo")
        caja.pack(fill="both", expand=True, padx=self.px(24), pady=self.px(20))
        self.p(self.por_idioma(tk.Label(caja, font=self.titular(34), anchor="w"), "Traductor de texto"), bg="fondo",
               fg="texto").pack(fill="x")
        arriba = self.p(tk.Frame(caja), bg="fondo")
        arriba.pack(fill="x", pady=(self.px(10), self.px(12)))
        self.sentido = VarT(value=f"{IDIOMAS[self.mi][0]} → {IDIOMAS[self.idioma][0]}")
        self.combo(arriba, "sentido", self.pares_texto(), self.sentido, 20).pack(side="left")
        self.boton(arriba, "Invertir", self.invertir_texto).pack(side="left", padx=self.px(8))
        self.etiqueta(arriba, "Escribí o pegá el texto y tocá Traducir (o Ctrl+Enter).", 13, rol="suave",
                      fondo="fondo").pack(side="left", padx=self.px(10))

        cajas = self.p(tk.Frame(caja), bg="fondo")
        cajas.pack(fill="both", expand=True)
        cajas.columnconfigure((0, 1), weight=1, uniform="t")
        cajas.rowconfigure(0, weight=1)
        m1, m2 = self.tarjeta(cajas), self.tarjeta(cajas)
        m1.grid(row=0, column=0, sticky="nsew", padx=(0, self.px(8)))
        m2.grid(row=0, column=1, sticky="nsew", padx=(self.px(8), 0))
        self.txt_in = tk.Text(m1, height=6, wrap="word", font=self.fuente(17), undo=True, relief="flat", bd=0,
                              padx=self.px(16), pady=self.px(14), highlightthickness=0)
        self.p(self.txt_in, bg="panel", fg="texto", insertbackground="texto", selectbackground="acento")
        self.txt_out = tk.Text(m2, height=6, wrap="word", font=self.fuente(17, "bold"), relief="flat", bd=0,
                               padx=self.px(16), pady=self.px(14), highlightthickness=0, state="disabled")
        self.p(self.txt_out, bg="sel", fg="texto", selectbackground="acento")
        self.txt_in.pack(fill="both", expand=True)
        self.txt_out.pack(fill="both", expand=True)
        self.txt_in.bind("<Control-Return>", lambda e: (self.traducir_texto(), "break")[1])

        abajo = self.p(tk.Frame(caja), bg="fondo")
        abajo.pack(fill="x", pady=(self.px(12), 0))
        self.btn_traducir = self.boton(abajo, "Traducir", self.traducir_texto, primario=True)
        self.btn_traducir.pack(side="left")
        for txt, cmd in (("Borrar", self.borrar_texto), ("Copiar traducción", self.copiar_texto),
                         ("Escuchar", lambda: self.decir_texto(False)),
                         ("Decirlo en la reunión", lambda: self.decir_texto(True))):
            self.boton(abajo, txt, cmd).pack(side="left", padx=(self.px(8), 0))
        self.aviso_texto = self.etiqueta(abajo, "", 13, rol="suave", fondo="fondo")
        self.aviso_texto.pack(side="left", padx=self.px(12))

    def _idiomas_texto(self):
        codigo = {v[0]: k for k, v in IDIOMAS.items()}
        de, a = self.sentido.get().split(" → ")
        return codigo[de], codigo[a]

    def _poner_salida(self, texto):
        self.txt_out.configure(state="normal")
        self.txt_out.delete("1.0", "end")
        self.txt_out.insert("1.0", texto)
        self.txt_out.configure(state="disabled")

    def invertir_texto(self):
        de, a = self.sentido.get().split(" → ")
        self.sentido.set(f"{a} → {de}")
        salida = self.txt_out.get("1.0", "end").strip()
        if salida:
            self.txt_in.delete("1.0", "end")
            self.txt_in.insert("1.0", salida)
            self._poner_salida("")

    def borrar_texto(self):
        self.txt_in.delete("1.0", "end")
        self._poner_salida("")
        self.aviso_texto["text"] = ""

    def traducir_texto(self):
        texto = self.txt_in.get("1.0", "end").strip()
        if not texto:
            return
        if not self.motores:
            self.aviso_texto["text"] = T("Esperá a que termine de cargar…")
            return
        de, a = self._idiomas_texto()
        self.aviso_texto["text"] = T("Traduciendo…")
        self.pedido_texto = getattr(self, "pedido_texto", 0) + 1
        mio = self.pedido_texto

        def trabajo():
            try:
                partes = [self.motores["trad"].traducir(l, de, a) if l.strip() else "" for l in texto.split("\n")]
                res = "\n".join(partes)
                if mio == self.pedido_texto:  # si pediste otra traducción, esta vieja no pisa la nueva
                    self.after(0, lambda: (self._poner_salida(res), self.aviso_texto.configure(text="")))
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                self.after(0, lambda: self.aviso_texto.configure(text=T("Error: {t}").format(t=T(msg))))
        threading.Thread(target=trabajo, daemon=True).start()

    def copiar_texto(self):
        t = self.txt_out.get("1.0", "end").strip()
        if t:
            self.clipboard_clear()
            self.clipboard_append(t)
            self.aviso_texto["text"] = T("Copiado")

    def decir_texto(self, en_reunion):
        t = self.txt_out.get("1.0", "end").strip()
        if not t or not self.motores:
            return
        _, a = self._idiomas_texto()
        if en_reunion and a == self.mi:
            self.aviso_texto["text"] = T("En la reunión se dice en el otro idioma: tocá Invertir.")
            return
        destinos = []
        if en_reunion:
            destinos.append(self.idx("sal_out"))
            if self.oirme.get():
                destinos.append(self.idx("sal_mon"))
        else:
            destinos.append(self.idx("sal_mon" if a != self.mi else "ent_out"))
        destinos = [d for d in destinos if d is not None]
        if not destinos:
            self.aviso_texto["text"] = T("Elegí los dispositivos en Ajustes.")
            return
        self.aplicar_voces()
        self.aviso_texto["text"] = T("Generando voz…")

        def hablar():
            try:
                s = self.sint(a)
                audio = s.sintetizar(t)
                hilos = []
                for d in destinos:
                    def tocar(d=d):
                        sr = int(sd.query_devices(d)["default_samplerate"])
                        with sd.OutputStream(samplerate=sr, channels=1, device=d, dtype="float32") as o:
                            o.write(remuestrear(audio, s.sr, sr).reshape(-1, 1))
                    h = threading.Thread(target=tocar, daemon=True)
                    h.start()
                    hilos.append(h)
                self.after(0, lambda: self.aviso_texto.configure(text=T("Sonando…")))
                for h in hilos:
                    h.join()
                self.after(0, lambda: self.aviso_texto.configure(text=""))
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                self.after(0, lambda: self.aviso_texto.configure(text=T("Error: {t}").format(t=T(msg))))
        threading.Thread(target=hablar, daemon=True).start()

    # ------------------------------------------------------------ voces y ajustes
    def titulo_pagina(self, padre, titulo, sub):
        caja = self.p(tk.Frame(padre), bg="fondo")
        caja.pack(fill="both", expand=True, padx=self.px(24), pady=self.px(20))
        self.p(self.por_idioma(tk.Label(caja, font=self.titular(34), anchor="w"), titulo), bg="fondo",
               fg="texto").pack(fill="x")
        self.etiqueta(caja, sub, 14, rol="suave", fondo="fondo").pack(fill="x", pady=(0, self.px(16)))
        return caja

    def seccion(self, padre, titulo):
        tj = self.tarjeta(padre)
        tj.pack(fill="x", pady=(0, self.px(14)))
        cont = self.p(tk.Frame(tj), bg="panel")
        cont.pack(fill="x", padx=self.px(18), pady=self.px(14))
        cont.columnconfigure(1, weight=1)
        self.p(self.por_idioma(tk.Label(cont, font=self.titular(22), anchor="w"), titulo), bg="panel", fg="texto").grid(
            row=0, column=0, columnspan=3, sticky="w", pady=(0, self.px(8)))
        return cont

    def fila(self, cont, n, texto, widget, extra=None):
        self.etiqueta(cont, texto, 14).grid(row=n, column=0, sticky="w", pady=self.px(5), padx=(0, self.px(16)))
        widget.grid(row=n, column=1, sticky="ew", pady=self.px(5))
        if extra is not None:
            extra.grid(row=n, column=2, padx=(self.px(8), 0), pady=self.px(5))

    def ayuda(self, cont, n, texto):
        lb = self.etiqueta(cont, texto, 13, rol="suave", wraplength=self.px(380))
        lb.grid(row=n, column=0, columnspan=3, sticky="w", pady=(self.px(6), 0))
        return lb

    def armar_voces(self, pag):
        caja = self.titulo_pagina(pag, "Voces", "Elegí cómo te escuchan en la reunión y cómo te llega la traducción.")
        c = self.seccion(caja, "Tu voz en {n}")
        self.por_idioma(c.grid_slaves(row=0, column=0)[0], "Tu voz en {n}")
        self.fila(c, 1, "La reunión es en", self.selector_idioma(c, 34))
        cb = self.combo(c, "voz_en", list(self.voces()), self.voz_en, 34)
        cb.bind("<<ComboboxSelected>>", lambda e: self.aplicar_voces())
        self.probar_en = self.boton(c, "Probar", lambda: self.probar_voz(self.idioma), state="disabled")
        self.fila(c, 2, "Así te escuchan", cb, self.probar_en)
        self.por_idioma(self.ayuda(c, 3, ""), "Es la voz que sale hacia la reunión cuando hablás en {mi}.")
        c = self.seccion(caja, "La voz en {mi}")
        self.por_idioma(c.grid_slaves(row=0, column=0)[0], "La voz en {mi}")
        self.fila(c, 1, "Yo hablo en", self.selector_mi(c, 34))
        cb = self.combo(c, "voz_es", list(voces_llegada(self.mi)), self.voz_es, 34)
        cb.bind("<<ComboboxSelected>>", lambda e: self.aplicar_voces())
        self.probar_es = self.boton(c, "Probar", lambda: self.probar_voz(self.mi), state="disabled")
        self.fila(c, 2, "Así te llega", cb, self.probar_es)
        self.ayuda(c, 3, "Es la voz que te dice en tus auriculares lo que dicen en la reunión.")

    def armar_ajustes(self, pag):
        caja = self.titulo_pagina(pag, "Ajustes", "Diseño, micrófono, auriculares y el cable virtual que usa la reunión.")
        self.armar_selector_diseno(caja)
        cols = self.p(tk.Frame(caja), bg="fondo")
        cols.pack(fill="both", expand=True)
        cols.columnconfigure((0, 1), weight=1, uniform="a")
        izq, der = self.p(tk.Frame(cols), bg="fondo"), self.p(tk.Frame(cols), bg="fondo")
        izq.grid(row=0, column=0, sticky="new", padx=(0, self.px(8)))
        der.grid(row=0, column=1, sticky="new", padx=(self.px(8), 0))
        c = self.seccion(izq, "Idiomas")
        par = self.p(tk.Frame(c), bg="panel")  # los dos en una fila, así la página entra entera
        par.grid(row=1, column=0, columnspan=3, sticky="ew", pady=self.px(5))
        par.columnconfigure((1, 3), weight=1)
        self.etiqueta(par, "Yo hablo en", 14).grid(row=0, column=0, padx=(0, self.px(10)))
        self.selector_mi(par, 6).grid(row=0, column=1, sticky="ew")
        self.etiqueta(par, "La reunión es en", 14).grid(row=0, column=2, padx=(self.px(20), self.px(10)))
        self.selector_idioma(par, 6).grid(row=0, column=3, sticky="ew")
        c = self.seccion(izq, "Tu voz hacia la reunión")
        self.fila(c, 1, "Micrófono", self.combo(c, "sal_in", [n for _, n in self.ins], ancho=20))
        self.fila(c, 2, "Salida a la reunión", self.combo(c, "sal_out", [n for _, n in self.outs], ancho=20))
        chk = self.p(tk.Checkbutton(c, variable=self.oirme, font=self.fuente(14),
                                    highlightthickness=0, bd=0, cursor="hand2"),
                     bg="panel", fg="texto", activebackground="panel", activeforeground="texto", selectcolor="campo")
        self.por_idioma(chk, "Escucharme en")
        chk.grid(row=3, column=0, sticky="w", pady=self.px(5), padx=(0, self.px(16)))
        self.combo(c, "sal_mon", [n for _, n in self.outs], ancho=20).grid(row=3, column=1, sticky="ew", pady=self.px(5))
        self.ayuda(c, 4, "En Teams, Zoom o Meet elegí como micrófono CABLE Output.")
        c = self.seccion(der, "La reunión hacia vos")
        self.fila(c, 1, "Auriculares", self.combo(c, "ent_out", [n for _, n in self.outs], ancho=20))
        self.por_idioma(self.ayuda(c, 2, ""), "No hay que tocar nada en la reunión: el traductor escucha lo que suena en "
                                              "tus auriculares y te lo dice en {mi}. Usá auriculares.")
        c = self.seccion(der, "Motor")
        self.fila(c, 1, "Modelo de oído", self.combo(c, "modelo", MODELOS_OIDO, self.modelo, 14),
                  self.boton(c, "Recargar", self.cargar))
        botones = self.p(tk.Frame(c), bg="panel")
        botones.grid(row=2, column=0, columnspan=3, sticky="w", pady=(self.px(8), 0))
        self.boton(botones, "Buscar dispositivos de nuevo", self.actualizar).pack(side="left")

    # ------------------------------------------------------------ piezas
    def _inicial(self, clave, patron, excl):
        lista = self.ins if clave == "sal_in" else self.outs
        nombres = [n for _, n in lista]
        return self.cfg.get(clave) if self.cfg.get(clave) in nombres else buscar(lista, patron, excl)

    def refrescar_dispositivos(self):
        self.ins, self.outs = dispositivos("in"), dispositivos("out")

    def idx(self, k: str):
        lista = self.ins if k == "sal_in" else self.outs
        return next((i for i, n in lista if n == self.v[k].get()), None)

    def actualizar(self):
        self.refrescar_dispositivos()
        for k in self.v:
            lista = self.ins if k == "sal_in" else self.outs
            for cb in self.cbs.get(k, []):
                cb["values"] = [n for _, n in lista]
        self.repintar_estado()

    def mostrar(self, nombre, original, traducido):
        def _():
            quien = "Vos" if nombre == "Yo" else "Reunión"
            texto, _, tiempo = traducido.partition("   [")
            total = None
            if tiempo:
                try:
                    total = sum(float(x) for x in re.findall(r"(\d+\.\d)s", tiempo))
                except ValueError:
                    total = None
            self.log.configure(state="normal")
            self.log.insert("end", f"{T(quien)}   {time.strftime('%H:%M')}\n", "quien")
            self.log.insert("end", f"{original}\n", "orig")
            self.log.insert("end", texto, "trad")
            if total:
                self.log.insert("end", T("   tardó {s} s").format(s=textos.numero(total)), "tiempo")
            self.log.insert("end", "\n\n")
            self.log.see("end")
            self.log.configure(state="disabled")
            if self._ultimo:
                self._previo = self._ultimo
                q, tr = self._ultimo
                self.ult_prev.configure(text=f"{T(q)}: {tr}")
            self._ultimo = (quien, texto)
            self.ult_quien.configure(text=T(quien))
            self.ult_trad.configure(text=texto)
            self.ult_orig.configure(text=original)
            if total:
                self.demoras["sal" if nombre == "Yo" else "ent"] = total
                self._tardo = total
            self.actualizar_ui()
            if nombre != "Yo":
                self.mostrar_subtitulo(quien, texto, original)
        self.after(0, _)

    # ------------------------------------------------------------ modelos
    def cargar(self):
        self.poner_estado("Cargando modelos…", "aviso")
        self.motores = None
        self.actualizar_ui()
        for b in (self.probar_en, self.probar_es):
            b["state"] = "disabled"
        nombre_modelo = self.modelo.get()  # tkinter no se toca desde otros hilos
        L, MI = self.idioma, self.mi

        def trabajo():
            try:
                m = {"asr": Reconocedor(nombre_modelo), "trad": Traductor(),
                     "en": Sintetizador("en"), "es": Sintetizador("es")}
                for x in (L, MI):
                    if x not in m:
                        m[x] = Sintetizador(x)
                        m[x].sintetizar(IDIOMAS[x][3])  # carga el lector del idioma antes de la reunión
                self.after(0, self.listo, m)
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                self.after(0, lambda: (self.poner_estado("Error al cargar", "error"), messagebox.showerror(T("Error"), T(msg))))
        threading.Thread(target=trabajo, daemon=True).start()

    def listo(self, m):
        self.motores = m
        L, MI = self.idioma, self.mi
        threading.Thread(target=lambda: (m["trad"].traducir("hola", MI, L), m["trad"].traducir("hola", L, MI)),
                         daemon=True).start()  # precalienta el traductor
        self.aplicar_voces()
        self.marcar_listo()

    def marcar_listo(self):
        self.poner_estado("Listo, sin internet", "ok")
        for b in (self.probar_en, self.probar_es):
            b["state"] = "normal"
        self.actualizar_ui()

    def aplicar_voces(self):
        if self.motores:
            voces = self.voces()
            v = voces.get(self.voz_en.get(), next(iter(voces.values())))
            m = self.motor_voz(self.idioma)
            m.estilo = "vigilante" if v == "estilo:vigilante" else None
            if ":" not in v:
                m.voz = v
            if v == "estilo:clon":  # tu voz queda lista para los 7 idiomas: cambiar de idioma no espera
                self.cargar_clon()
                self.cargar_multi()
            llega = voces_llegada(self.mi)
            v2 = llega.get(self.voz_es.get(), next(iter(llega.values())))
            m2 = self.motor_voz(self.mi)  # la voz con que te llega la traducción
            m2.estilo = None
            if ":" not in v2:
                m2.voz = v2

    def sint(self, idioma):
        """Sintetizador a usar: tu voz clonada si está elegida y lista; si no, Kokoro."""
        if idioma == self.idioma and self.voces().get(self.voz_en.get()) == "estilo:clon":
            return TuVoz(self, idioma)  # siempre tu voz: si está cargando, espera (nunca otra voz)
        return self.motor_voz(idioma)

    def esperar_tu_voz(self, idioma, limite_s=600):
        """Devuelve tu voz para ese idioma; si no está lista la carga y espera. Se llama desde hilos de trabajo."""
        multi = idioma in IDIOMAS_MULTI
        pedido, t0 = None, time.time()
        while True:
            if multi and self.multi_listo:
                return SintetizadorMulti(idioma, self.motores["asr"])
            if not multi and self.clon is not None:
                return self.clon if idioma == "en" else SintetizadorClon(self.motor_voz(idioma))
            cargando = self.cargando_multi if multi else self.cargando_clon
            if not cargando:
                if pedido is None:
                    pedido = time.time()
                    self.after(0, self.cargar_multi if multi else self.cargar_clon)
                elif time.time() - pedido > 5:
                    raise RuntimeError("No cargó tu voz. Probá de nuevo en un rato.")
            if time.time() - t0 > limite_s:
                raise RuntimeError("Tu voz tardó demasiado en cargar.")
            time.sleep(0.25)

    def estado_tu_voz(self):
        """"Listo" recién cuando tu voz está cargada para los 7 idiomas."""
        if self.clon is not None and self.multi_listo:
            self.poner_estado("Listo, con tu voz", "ok")
        else:
            self.poner_estado("Cargando tu voz…", "aviso")

    def cargar_multi(self):
        if self.cargando_multi or self.multi_listo:
            return
        self.cargando_multi = True
        self.poner_estado("Cargando tu voz…", "aviso")

        def trabajo():
            try:
                self.servidor_multi = iniciar_servidor_multi()
                self.multi_listo = True
                self.after(0, self.estado_tu_voz)
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                self.after(0, lambda: (self.poner_estado("No cargó tu voz", "error"),
                                       messagebox.showerror(T("Tu voz"), T(msg))))
            finally:
                self.cargando_multi = False
        threading.Thread(target=trabajo, daemon=True).start()

    def cargar_clon(self):
        if self.cargando_clon or self.clon is not None:
            return
        self.cargando_clon = True
        self.poner_estado("Cargando tu voz…", "aviso")

        def trabajo():
            try:
                self.servidor_clon = iniciar_servidor_clon()
                self.clon = SintetizadorClon(self.motores["en"])
                self.after(0, self.estado_tu_voz)
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                self.after(0, lambda: (self.poner_estado("No cargó tu voz", "error"),
                                       messagebox.showerror(T("Tu voz"), T(msg))))
            finally:
                self.cargando_clon = False
        threading.Thread(target=trabajo, daemon=True).start()

    def probar_voz(self, idioma):
        self.aplicar_voces()
        dev = self.idx("sal_mon" if idioma != self.mi else "ent_out")
        if dev is None:
            messagebox.showinfo(T("Probar voz"), T("Elegí tus auriculares en Ajustes."))
            return
        frase = IDIOMAS[idioma][4] if idioma in IDIOMAS else "Hola a todos, un gusto conocerlos. Me alegra estar acá hoy."

        def hablar():
            try:
                s = self.sint(idioma)
                audio = s.sintetizar(frase)
                sr = int(sd.query_devices(dev)["default_samplerate"])
                with sd.OutputStream(samplerate=sr, channels=1, device=dev, dtype="float32") as o:
                    o.write(remuestrear(audio, s.sr, sr).reshape(-1, 1))
            except Exception as e:  # noqa: BLE001
                msg = str(e)
                self.after(0, lambda: messagebox.showerror(T("Error"), T(msg)))
        threading.Thread(target=hablar, daemon=True).start()

    # ------------------------------------------------------------ direcciones
    def alternar(self, clave):
        if clave in self.dirs:
            self.dirs.pop(clave).detener()
            self.actualizar_ui()
            return True
        if clave == "ent":
            e, s = "LOOP:" + self.v["ent_out"].get(), self.idx("ent_out")
        else:
            e, s = self.idx("sal_in"), self.idx("sal_out")
        if e is None or s is None:
            messagebox.showwarning(T("Faltan dispositivos"), T("Elegí el micrófono, los auriculares y el cable en Ajustes."))
            return False
        if clave == "sal" and "cable" in self.v["sal_in"].get().lower():
            messagebox.showwarning(T("Ojo"), T("El micrófono no puede ser un cable virtual (se arma un bucle)."))
            return False
        try:
            self.aplicar_voces()
            de, a = (self.mi, self.idioma) if clave == "sal" else (self.idioma, self.mi)
            mon = self.idx("sal_mon") if (clave == "sal" and self.oirme.get()) else None
            d = Direccion("Yo" if clave == "sal" else "Reunión", e, s, de, a,
                          self.motores["asr"], self.motores["trad"], self.sint(a), self.mostrar, monitor=mon,
                          silencio_ms=600 if clave == "ent" else 300)
            d.iniciar()
        except Exception as ex:  # noqa: BLE001
            messagebox.showerror(T("Error"), T(str(ex)))
            return False
        self.dirs[clave] = d
        self.actualizar_ui()
        self.guardar()
        return True

    def iniciar_o_detener(self):
        if not self.motores:
            return
        if self.dirs:
            self.detener_todo()
        else:
            self.iniciar_modo()

    def iniciar_modo(self):
        for c in next(m[4] for m in MODOS if m[0] == self.modo):
            if c not in self.dirs and not self.alternar(c):
                break
        self.actualizar_ui()

    def detener_todo(self):
        for c in list(self.dirs):
            self.alternar(c)
        self.actualizar_ui()

    def guardar(self):
        BASE.mkdir(parents=True, exist_ok=True)
        cfg = {k: v.get() for k, v in self.v.items()}
        self.voces_elegidas[self.idioma] = self.voz_en.get()
        self.voces_llegada[self.mi] = self.voz_es.get()
        cfg.update(idioma=self.idioma, voces_reunion=self.voces_elegidas, modelo=self.modelo.get(), mi_idioma=self.mi,
                   voces_llegada=self.voces_llegada,
                   voz_en=self.voces_elegidas.get("en") or self.voz_en.get(),
                   voz_es=self.voces_llegada.get("es") or self.voz_es.get(),
                   oirme=bool(self.oirme.get()), tema=self.tema, modo=self.modo, diseno=self.diseno)
        CONFIG.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), "utf-8")

    def cerrar(self):
        for d in self.dirs.values():
            d.detener()
        for srv in (self.servidor_clon, self.servidor_multi):
            if srv is not None:
                srv.kill()
        self.guardar()
        self.destroy()


if __name__ == "__main__":
    App().mainloop()
