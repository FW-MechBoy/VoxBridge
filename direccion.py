"""Una dirección de traducción: captura -> corta frases por silencio -> traduce -> reproduce."""
from __future__ import annotations

import queue
import re
import threading
import time
from typing import Callable

import numpy as np
import sounddevice as sd

from motores import Reconocedor, Sintetizador, Traductor, remuestrear

SR = 16000
BLOQUE = 480  # 30 ms


def abrir_salida(dispositivo: int, sr_voz: int):
    """Abre la salida a la frecuencia de la voz y deja que Windows la convierta: queda limpia.
    Estirarla a mano (interpolar) la dejaba metálica. Si el dispositivo no acepta esa frecuencia, se estira como antes."""
    try:
        return sd.OutputStream(samplerate=sr_voz, channels=1, device=dispositivo, dtype="float32"), sr_voz
    except Exception:  # noqa: BLE001
        sr = int(sd.query_devices(dispositivo)["default_samplerate"])
        return sd.OutputStream(samplerate=sr, channels=1, device=dispositivo, dtype="float32"), sr


class Reproductor:
    """Reproduce trozos de audio en cuanto llegan, sin esperar a que esté todo."""

    def __init__(self, dispositivo: int, sr_origen: int):
        self.sr_origen = sr_origen
        self.cola: queue.Queue = queue.Queue()
        self.stream, self.sr = abrir_salida(dispositivo, sr_origen)
        self.stream.start()
        self.hilo = threading.Thread(target=self._correr, daemon=True)
        self.hilo.start()

    def _correr(self):
        while True:
            x = self.cola.get()
            if x is None:
                break
            self.stream.write(remuestrear(x, self.sr_origen, self.sr).reshape(-1, 1))
        self.stream.stop()
        self.stream.close()

    def poner(self, audio):
        self.cola.put(audio)

    def terminar(self):
        self.cola.put(None)
        self.hilo.join()


class Direccion:
    def __init__(self, nombre: str, entrada: int, salida: int, de: str, a: str,
                 asr: Reconocedor, trad: Traductor, tts: Sintetizador,
                 al_texto: Callable[[str, str, str], None],
                 umbral: float = 0.012, silencio_ms: int = 300, max_s: float = 12.0,
                 monitor: int | None = None):
        if entrada == salida:
            raise ValueError("Entrada y salida no pueden ser el mismo dispositivo")
        self.monitor = monitor
        self.reproduciendo = False
        self._lp_resto = np.zeros(0, np.float32)
        self.nombre, self.entrada, self.salida, self.de, self.a = nombre, entrada, salida, de, a
        self.asr, self.trad, self.tts, self.al_texto = asr, trad, tts, al_texto
        self.umbral, self.silencio_bloques = umbral, silencio_ms // 30
        self.max_bloques = int(max_s * 1000 / 30)
        self.frases: queue.Queue = queue.Queue()
        self.activo = False
        self.nivel = 0.0

    # --- captura (callback de audio: liviano) ---
    def _callback(self, indata, frames, t, status):
        self._bloque(indata[:, 0].copy())

    def _callback_loopback(self, in_data, frame_count, time_info, status):
        """Audio de lo que suena en los auriculares (WASAPI loopback) -> mono 16 kHz."""
        import pyaudiowpatch as pa
        x = np.frombuffer(in_data, np.int16).astype(np.float32) / 32768.0
        x = x.reshape(-1, self._lp_canales)[:, :2].mean(axis=1)  # stereo -> mono
        self._lp_resto = np.concatenate([self._lp_resto, remuestrear(x, self._lp_sr, SR)])
        while len(self._lp_resto) >= BLOQUE:
            b, self._lp_resto = self._lp_resto[:BLOQUE], self._lp_resto[BLOQUE:]
            self._bloque(b)
        return (None, pa.paContinue)

    def _bloque(self, b):
        if self.reproduciendo:  # mientras suena la traducción no escuchamos (evita bucles)
            self._buf, self._silencio = [], 0
            return
        rms = float(np.sqrt(np.mean(b * b)))
        self.nivel = rms
        if rms > self.umbral:
            self._buf.append(b)
            self._silencio = 0
        elif self._buf:
            self._buf.append(b)
            self._silencio += 1
        if self._buf and (self._silencio >= self.silencio_bloques or len(self._buf) >= self.max_bloques):
            audio = np.concatenate(self._buf)
            self._buf, self._silencio = [], 0
            if len(audio) > SR * 0.4:  # descarta ruidos cortos
                self.frases.put(audio)

    # --- procesamiento ---
    def _trabajador(self):
        sr_out = int(sd.query_devices(self.salida)["default_samplerate"])
        while self.activo:
            try:
                audio = self.frases.get(timeout=0.3)
            except queue.Empty:
                continue
            try:
                t0 = time.time()
                texto = self.asr.transcribir(audio, self.de)
                if not texto:
                    continue
                t1 = time.time()
                traducido = self.trad.traducir(texto, self.de, self.a)
                t2 = time.time()
                self.reproduciendo = True
                # se habla por frases: la primera ya suena mientras se prepara la siguiente
                reps = []
                partes = [p for p in re.split(r"(?<=[.!?;:])\s+", traducido.strip()) if p] or [traducido]
                t_voz = None
                for p in partes:
                    audio_p = self.tts.sintetizar(p)
                    if t_voz is None:
                        t_voz = time.time() - t2
                        # recién ahora se sabe a qué frecuencia sale la voz (tu voz sale a 22050, no a 24000)
                        reps = [Reproductor(self.salida, self.tts.sr)]
                        if self.monitor is not None:
                            reps.append(Reproductor(self.monitor, self.tts.sr))
                    for r in reps:
                        r.poner(audio_p)
                self.al_texto(self.nombre, texto,
                              f"{traducido}   [oír {t1 - t0:.1f}s · traducir {t2 - t1:.1f}s · 1ª voz {t_voz:.1f}s]")
                for r in reps:
                    r.terminar()
                time.sleep(0.3)  # deja morir el eco antes de volver a escuchar
            except Exception as e:  # noqa: BLE001
                self.al_texto(self.nombre, "[error]", str(e))
            finally:
                self.reproduciendo = False

    def _reproducir(self, voz, dispositivo: int):
        sr = int(sd.query_devices(dispositivo)["default_samplerate"])
        datos = remuestrear(voz, self.tts.sr, sr)
        with sd.OutputStream(samplerate=sr, channels=1, device=dispositivo, dtype="float32") as s:
            s.write(datos.reshape(-1, 1))

    def iniciar(self):
        self._buf, self._silencio = [], 0
        self.activo = True
        self.hilo = threading.Thread(target=self._trabajador, daemon=True)
        self.hilo.start()
        if isinstance(self.entrada, str) and self.entrada.startswith("LOOP:"):
            self._iniciar_loopback(self.entrada[5:])
            return
        self.stream = sd.InputStream(samplerate=SR, channels=1, blocksize=BLOQUE,
                                     device=self.entrada, dtype="float32", callback=self._callback)
        self.stream.start()

    def _iniciar_loopback(self, nombre: str):
        """Escucha lo que suena en esos auriculares, sin cables virtuales."""
        import pyaudiowpatch as pa
        self._pa = pa.PyAudio()
        clave = nombre.split("(")[-1].split(")")[0].strip() if "(" in nombre else nombre
        dev = next((d for d in self._pa.get_loopback_device_info_generator()
                    if clave.lower() in d["name"].lower()), None)
        if dev is None:
            raise RuntimeError(f"No encontré '{nombre}' para escuchar la reunión")
        self._lp_sr = int(dev["defaultSampleRate"])
        self._lp_canales = int(dev["maxInputChannels"])
        self.stream = self._pa.open(format=pa.paInt16, channels=self._lp_canales, rate=self._lp_sr,
                                    input=True, input_device_index=dev["index"],
                                    frames_per_buffer=int(self._lp_sr * 0.03),
                                    stream_callback=self._callback_loopback)
        self.stream.start_stream()

    def detener(self):
        self.activo = False
        if getattr(self, "_pa", None):
            self.stream.stop_stream()
            self.stream.close()
            self._pa.terminate()
            self._pa = self.stream = None
            return
        if getattr(self, "stream", None):
            self.stream.stop()
            self.stream.close()
            self.stream = None
