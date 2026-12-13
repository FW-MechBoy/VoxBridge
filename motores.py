"""Motores 100% locales: voz->texto (faster-whisper), traducción (Argos) y texto->voz (Piper)."""
from __future__ import annotations

import os
import threading
import urllib.request
from pathlib import Path

import numpy as np


def _registrar_cuda() -> None:
    """Hace visibles las DLL de CUDA instaladas por pip (nvidia-cublas/cudnn)."""
    import sys
    rutas = list(sys.path)
    if getattr(sys, "frozen", False):
        rutas.insert(0, getattr(sys, "_MEIPASS", str(Path(sys.executable).parent)))
    for p in rutas:
        base = Path(p) / "nvidia"
        if base.is_dir():
            for b in base.glob("*/bin"):
                os.add_dll_directory(str(b))
                os.environ["PATH"] = str(b) + os.pathsep + os.environ["PATH"]


_registrar_cuda()

BASE = Path(os.getenv("TRADUCTOR_BASE", Path.home() / ".traductor-local"))  # configuración del usuario
MODELOS = Path(os.getenv("TRADUCTOR_MODELOS", BASE))  # modelos (en el programa portable, vienen en su carpeta)
WHISPER_DIR = os.getenv("TRADUCTOR_WHISPER")  # carpeta con los modelos de oído incluidos (sin descargas)
VOCES_DIR = MODELOS / "voces"

# Voces Piper (Hugging Face rhasspy/piper-voices)
VOCES = {
    "en": "en/en_US/lessac/medium/en_US-lessac-medium",
    "es": "es/es_AR/daniela/high/es_AR-daniela-high",
    "de": "de/de_DE/thorsten/high/de_DE-thorsten-high",
}
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/main/"


def log(msg: str) -> None:
    print(msg, flush=True)


# ---------------------------------------------------------------- Voz a texto
class Reconocedor:
    def __init__(self, modelo: str = "medium"):
        from faster_whisper import WhisperModel

        self.model = None
        for device, ctype in (("cuda", "float16"), ("cpu", "int8")):
            try:
                extra = {"download_root": WHISPER_DIR, "local_files_only": True} if WHISPER_DIR else {}
                self.model = WhisperModel(modelo, device=device, compute_type=ctype, **extra)
                # prueba corta: en algunos equipos CUDA carga pero falla al usarse
                list(self.model.transcribe(np.zeros(16000, np.float32), language="en")[0])
                self.device = device
                break
            except Exception as e:  # noqa: BLE001
                log(f"[whisper] {device} no disponible: {e}")
                self.model = None
        if self.model is None:
            raise RuntimeError("No se pudo cargar Whisper")
        log(f"[whisper] modelo '{modelo}' en {self.device}")
        self.lock = threading.Lock()

    def palabras(self, audio16k: np.ndarray, idioma: str) -> list[tuple[str, float]]:
        """Palabras con el segundo en que termina cada una."""
        with self.lock:
            segs, _ = self.model.transcribe(audio16k, language=idioma, beam_size=1, word_timestamps=True,
                                            condition_on_previous_text=False)
            return [(w.word, w.end) for s in segs for w in (s.words or [])]

    def transcribir(self, audio16k: np.ndarray, idioma: str) -> str:
        with self.lock:
            segs, _ = self.model.transcribe(
                audio16k, language=idioma, beam_size=1, vad_filter=True,
                condition_on_previous_text=False,
            )
            return " ".join(s.text.strip() for s in segs).strip()


# ---------------------------------------------------------------- Traducción
class Traductor:
    def __init__(self):
        import argostranslate.package as pkg
        import argostranslate.translate as tr

        instalados = {(p.from_code, p.to_code) for p in pkg.get_installed_packages()}
        faltan = [par for par in (("es", "en"), ("en", "es")) if par not in instalados]
        if faltan:
            log("[argos] descargando paquetes de idioma…")
            pkg.update_package_index()
            disp = pkg.get_available_packages()
            for a, b in faltan:
                p = next(x for x in disp if x.from_code == a and x.to_code == b)
                pkg.install_from_path(p.download())
        self.tr = tr

    def traducir(self, texto: str, de: str, a: str) -> str:
        if not texto:
            return ""
        out = self.tr.translate(texto, de, a)
        return rioplatense(out) if a == "es" else out


# ---------------------------------------------------------------- Texto a voz
def _descargar_voz(idioma: str) -> Path:
    VOCES_DIR.mkdir(parents=True, exist_ok=True)
    ruta = VOCES[idioma]
    onnx = VOCES_DIR / (Path(ruta).name + ".onnx")
    for ext in (".onnx", ".onnx.json"):
        destino = VOCES_DIR / (Path(ruta).name + ext)
        if not destino.exists():
            log(f"[piper] descargando {destino.name}…")
            tmp = destino.with_suffix(destino.suffix + ".part")
            urllib.request.urlretrieve(HF + ruta + ext, tmp)
            tmp.replace(destino)
    return onnx


KOKORO_DIR = MODELOS / "kokoro"
KOKORO_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"
# Voz por defecto y pronunciación de cada idioma (el alemán va con Piper: Kokoro no lo tiene)
KOKORO_VOCES = {"en": ("am_michael", "en-us"), "es": ("em_alex", "es"), "fr": ("ff_siwis", "fr-fr"),
                "pt": ("pm_alex", "pt-br"), "zh": ("zm_yunxi", "misaki-zh"), "ja": ("jm_kumo", "misaki-ja"),
                "hi": ("hm_omega", "hi")}
_kokoro = None
_g2p: dict = {}
_g2p_lock = threading.Lock()


def _fonemas(lang: str, texto: str) -> str:
    """Chino y japonés necesitan su propio lector (misaki): el genérico los pronuncia mal."""
    with _g2p_lock:
        if lang not in _g2p:
            if lang == "misaki-zh":
                from misaki import zh
                _g2p[lang] = zh.ZHG2P()
            else:
                from misaki import ja
                _g2p[lang] = ja.JAG2P()
        r = _g2p[lang](texto)
    return r[0] if isinstance(r, tuple) else r


class SintetizadorKokoro:
    """Voz masculina, más natural que Piper. Un solo modelo compartido."""

    def __init__(self, idioma: str):
        global _kokoro
        from kokoro_onnx import Kokoro

        if _kokoro is None:
            KOKORO_DIR.mkdir(parents=True, exist_ok=True)
            for nombre in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
                destino = KOKORO_DIR / nombre
                if not destino.exists():
                    log(f"[kokoro] descargando {nombre}…")
                    tmp = destino.with_suffix(destino.suffix + ".part")
                    urllib.request.urlretrieve(KOKORO_URL + nombre, tmp)
                    tmp.replace(destino)
            _kokoro = Kokoro(str(KOKORO_DIR / "kokoro-v1.0.onnx"), str(KOKORO_DIR / "voices-v1.0.bin"))
        self.voz, self.lang = KOKORO_VOCES[idioma]
        self.idioma = idioma
        self.sr = 24000

    estilo = None  # None | "vigilante"

    def sintetizar(self, texto: str) -> np.ndarray:
        if self.estilo == "vigilante":
            return self._vigilante(texto)
        if self.lang.startswith("misaki"):
            audio, sr = _kokoro.create(_fonemas(self.lang, texto), voice=self.voz, speed=1.0, is_phonemes=True)
        else:
            audio, sr = _kokoro.create(texto, voice=self.voz, speed=1.08, lang=self.lang)
        self.sr = sr
        return audio.astype(np.float32)

    def _vigilante(self, texto: str) -> np.ndarray:
        """Voz grave, seca y rasposa (estilo antihéroe de cómic). Efecto propio, no es la voz de nadie."""
        audio, sr = _kokoro.create(texto, voice="am_fenrir", speed=1.2, lang=self.lang)
        self.sr = sr
        x = remuestrear(audio.astype(np.float32), int(sr * 0.84), sr)  # más grave (y más lenta)
        x = np.tanh(2.2 * x) / np.tanh(2.2)  # saturación suave = aspereza
        env = np.convolve(np.abs(x), np.ones(240) / 240, mode="same")
        ruido = np.random.default_rng(1).standard_normal(len(x)).astype(np.float32)
        ruido = np.convolve(ruido, np.ones(3) / 3, mode="same")
        x = x + 0.09 * ruido * env  # rasposo
        return (x / max(1.0, float(np.max(np.abs(x))) / 0.95)).astype(np.float32)


def Sintetizador(idioma: str):
    if idioma not in KOKORO_VOCES:
        return SintetizadorPiper(idioma)
    try:
        return SintetizadorKokoro(idioma)
    except Exception as e:  # noqa: BLE001
        log(f"[kokoro] no disponible ({e}); uso Piper")
        return SintetizadorPiper(idioma)


class SintetizadorPiper:
    def __init__(self, idioma: str):
        self.idioma = idioma
        try:
            from piper_tts import PiperVoice
        except ImportError:
            from piper import PiperVoice

        self.modelo = PiperVoice.load(str(_descargar_voz(idioma)))
        self.sr = self.modelo.config.sample_rate
        self.voz, self.estilo = None, None  # una sola voz por idioma

    def sintetizar(self, texto: str) -> np.ndarray:
        """Devuelve audio float32 mono a self.sr."""
        partes = []
        if hasattr(self.modelo, "synthesize_stream_raw"):  # piper-tts 1.2
            for b in self.modelo.synthesize_stream_raw(texto):
                partes.append(np.frombuffer(b, np.int16))
        else:  # piper-tts >= 1.3
            for chunk in self.modelo.synthesize(texto):
                partes.append(np.frombuffer(chunk.audio_int16_bytes, np.int16))
        if not partes:
            return np.zeros(0, np.float32)
        return np.concatenate(partes).astype(np.float32) / 32768.0


def remuestrear(audio: np.ndarray, sr_in: int, sr_out: int) -> np.ndarray:
    if sr_in == sr_out or len(audio) == 0:
        return audio.astype(np.float32)
    n = int(len(audio) * sr_out / sr_in)
    x = np.linspace(0, len(audio) - 1, n)
    return np.interp(x, np.arange(len(audio)), audio).astype(np.float32)


# ---------------------------------------------------------------- Voz clonada (tu voz)
CLON_PUERTO = 8765
RAIZ = Path(__file__).resolve().parent


class SintetizadorClon:
    """Tu voz en cualquier idioma: una voz con acento nativo convertida a tu timbre por el servidor local."""

    def __init__(self, base, voz_base: str | None = None):
        self.base = base
        self.voz_base = voz_base or KOKORO_VOCES.get(getattr(base, "idioma", ""), (None,))[0]
        self.sr = 24000

    def sintetizar(self, texto: str) -> np.ndarray:
        voz, estilo = self.base.voz, self.base.estilo
        if self.voz_base and isinstance(self.base, SintetizadorKokoro):
            self.base.voz = self.voz_base
        self.base.estilo = None
        try:
            audio = self.base.sintetizar(texto)
        finally:
            self.base.voz, self.base.estilo = voz, estilo
        req = urllib.request.Request(f"http://127.0.0.1:{CLON_PUERTO}/", method="POST", data=audio.tobytes(),
                                     headers={"X-SR": str(self.base.sr)})
        with urllib.request.urlopen(req, timeout=60) as r:
            self.sr = int(r.headers.get("X-SR", 24000))
            return np.frombuffer(r.read(), np.float32).copy()


def iniciar_servidor_clon(esperar_s: int = 420):
    """Arranca el servidor de voz clonada y espera a que esté listo. Devuelve el proceso."""
    import subprocess
    sv = RAIZ / "seedvc"
    py = sv / "env" / "Scripts" / "python.exe"
    ref = sv / "ref_lucas_25s.wav"
    ckpt = sv / "runs" / "lucas" / "ft_model.pth"
    cfg = sv / "runs" / "lucas" / "config_dit_mel_seed_uvit_whisper_small_wavenet.yml"
    if not all(x.exists() for x in (py, ref, ckpt, cfg)):
        raise RuntimeError("Falta tu voz entrenada (carpeta seedvc)")
    p = subprocess.Popen([str(py), "-W", "ignore", str(sv / "servidor_voz.py"), str(ref), str(ckpt), str(cfg),
                          str(CLON_PUERTO)],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True,
                         creationflags=0x08000000)  # sin ventana
    import time
    t = time.time()
    while time.time() - t < esperar_s:
        linea = p.stdout.readline()
        if "LISTO" in linea:
            return p
        if p.poll() is not None:
            break
    p.kill()
    raise RuntimeError("No pudo arrancar la voz clonada")


# ---------------------------------------------------------------- Tu voz directa (portugués, alemán, chino, japonés, hindi)
MULTI_PUERTO = 8766
IDIOMAS_MULTI = ("pt", "de", "zh", "ja", "hi", "es")  # en inglés y francés sigue la conversión de arriba


def recortar_cola(audio: np.ndarray, sr: int, texto: str, asr, idioma: str) -> np.ndarray:
    """A veces la voz agrega una o dos palabras inventadas al final: el oído la escucha y corta lo que sobra."""
    import re
    from difflib import SequenceMatcher
    pal = asr.palabras(remuestrear(audio, sr, 16000), idioma)
    if len(pal) < 2:
        return audio
    def limpio(x: str) -> str:
        x = re.sub(r"[\W_]+", "", x.lower())
        try:  # chino y japonés: se compara cómo suena (el oído puede escribir otros caracteres para lo mismo)
            if idioma == "zh" and x:
                from pypinyin import lazy_pinyin
                return "".join(lazy_pinyin(x))
            if idioma == "ja" and x:
                import pyopenjtalk
                return pyopenjtalk.g2p(x, kana=True)
        except Exception:  # noqa: BLE001
            pass
        return x
    esperado, acumulado, mejor, k_mejor = limpio(texto), "", -1.0, len(pal) - 1
    for k, (w, _) in enumerate(pal):
        acumulado += limpio(w)
        parecido = SequenceMatcher(None, acumulado, esperado).ratio()
        if parecido >= mejor:  # con empate se queda con la más larga: nunca corta una palabra buena
            mejor, k_mejor = parecido, k
    if k_mejor == len(pal) - 1 or mejor < 0.6:  # nada que cortar, o el oído no está seguro
        return audio
    corte = int((pal[k_mejor][1] + 0.15) * sr)
    if corte >= len(audio):
        return audio
    x = audio[:corte].copy()
    n = min(len(x), int(0.03 * sr))
    x[-n:] *= np.linspace(1, 0, n, dtype=np.float32)
    log(f"[tu voz] corté al final: {''.join(w for w, _ in pal[k_mejor + 1:]).strip()}")
    return x


class SintetizadorMulti:
    """Tu voz hablando directo el idioma (Chatterbox multilingüe en un servidor local)."""

    def __init__(self, idioma: str, asr=None):
        self.idioma, self.sr, self.asr = idioma, 24000, asr
        self.voz, self.estilo = None, None

    def sintetizar(self, texto: str) -> np.ndarray:
        req = urllib.request.Request(f"http://127.0.0.1:{MULTI_PUERTO}/", method="POST", data=texto.encode("utf-8"),
                                     headers={"X-IDIOMA": self.idioma})
        with urllib.request.urlopen(req, timeout=120) as r:
            self.sr = int(r.headers.get("X-SR", 24000))
            audio = np.frombuffer(r.read(), np.float32).copy()
        if self.asr is not None:
            try:
                audio = recortar_cola(audio, self.sr, texto, self.asr, self.idioma)
            except Exception as e:  # noqa: BLE001
                log(f"[tu voz] no pude revisar el final: {e}")
        return audio


def iniciar_servidor_multi(esperar_s: int = 600):
    """Arranca el servidor de tu voz directa y espera a que esté listo. Devuelve el proceso."""
    import subprocess
    import time
    vm = RAIZ / "voz_multi"
    py, ref = vm / "env" / "Scripts" / "python.exe", RAIZ / "seedvc" / "ref_lucas_25s.wav"
    if not all(x.exists() for x in (py, ref, vm / "servidor_multi.py")):
        raise RuntimeError("Falta tu voz directa (carpeta voz_multi)")
    p = subprocess.Popen([str(py), "-W", "ignore", str(vm / "servidor_multi.py"), str(ref), str(MULTI_PUERTO)],
                         stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                         errors="replace", creationflags=0x08000000)  # sin ventana
    t = time.time()
    while time.time() - t < esperar_s:
        linea = p.stdout.readline()
        if "LISTO" in linea:
            return p
        if p.poll() is not None:
            break
    p.kill()
    raise RuntimeError("No pudo arrancar tu voz directa")


# ---------------------------------------------------------------- Español de acá (rioplatense)
_RIOPLATENSE = [
    # malas palabras y muletillas de España
    (r"\bjoder\b", "la puta madre"), (r"\bjod[íi]o\b", "jodido"), (r"\bhostias?\b", "la puta"),
    (r"\bgilipollas\b", "pelotudo"), (r"\bcabr[oó]n\b", "forro"), (r"\bco[ñn]o\b", "la puta madre"),
    (r"\bmierda\b", "mierda"), (r"\bt[íi]o\b", "loco"), (r"\bt[íi]a\b", "loca"),
    (r"\bvale\b", "dale"), (r"\bmola\b", "está buenísimo"), (r"\bguay\b", "copado"),
    (r"\bcoger\b", "agarrar"), (r"\bcoge\b", "agarra"), (r"\bcogí\b", "agarré"), (r"\bcogido\b", "agarrado"),
    # cosas
    (r"\bordenador(es)?\b", r"computadora\1"), (r"\bm[óo]vil(es)?\b", r"celular\1"),
    (r"\bcoches?\b", "auto"), (r"\bconducir\b", "manejar"), (r"\bzumo\b", "jugo"),
    (r"\bpatatas?\b", "papas"), (r"\bgafas\b", "anteojos"), (r"\bpiso\b", "departamento"),
    # vosotros -> ustedes
    (r"\bvosotros\b", "ustedes"), (r"\bvosotras\b", "ustedes"), (r"\bos\b", "les"),
    (r"\bvuestros?\b", "de ustedes"), (r"\bvuestras?\b", "de ustedes"),
    (r"\bhab[ée]is\b", "han"), (r"\bten[ée]is\b", "tienen"), (r"\bsois\b", "son"), (r"\best[áa]is\b", "están"),
    (r"\bpod[ée]is\b", "pueden"), (r"\bquer[ée]is\b", "quieren"), (r"\bsab[ée]is\b", "saben"),
    (r"\bhac[ée]is\b", "hacen"), (r"\bvais\b", "van"), (r"\bdec[íi]s\b", "dicen"),
    # tú -> vos (lo más común)
    (r"\bt[úu] eres\b", "vos sos"), (r"\beres\b", "sos"), (r"\bt[úu] tienes\b", "vos tenés"),
    (r"\btienes\b", "tenés"), (r"\bpuedes\b", "podés"), (r"\bquieres\b", "querés"),
    (r"\bsabes\b", "sabés"), (r"\bhaces\b", "hacés"), (r"\bdices\b", "decís"), (r"\bvienes\b", "venís"),
    (r"\btú\b", "vos"),
]


def rioplatense(texto: str) -> str:
    """Pasa el español de España que devuelve el traductor al español de Argentina."""
    import re
    for patron, nuevo in _RIOPLATENSE:
        def cambiar(mt, nuevo=nuevo):
            r = mt.expand(nuevo) if "\\" in nuevo else nuevo
            return r[:1].upper() + r[1:] if mt.group(0)[:1].isupper() else r
        texto = re.sub(patron, cambiar, texto, flags=re.IGNORECASE)
    return texto


def hay_gpu() -> bool:
    """True si hay una placa NVIDIA usable para el oído (Whisper)."""
    try:
        import ctranslate2
        return ctranslate2.get_cuda_device_count() > 0
    except Exception:  # noqa: BLE001
        return False
