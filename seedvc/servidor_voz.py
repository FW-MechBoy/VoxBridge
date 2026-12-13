"""Servidor local de "tu voz": convierte audio en inglés (acento nativo) a tu voz con Seed-VC ajustado.

Solo escucha en 127.0.0.1. Uso: python servidor_voz.py <referencia.wav> <checkpoint.pth> <config.yml> <puerto>
POST: cuerpo = audio float32 mono, cabecera X-SR = frecuencia. Respuesta: float32 + cabecera X-SR.
"""
import os
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from types import SimpleNamespace

os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd())

import librosa
import numpy as np
import torch
import torchaudio
from scipy import signal


def _peq(x, fs, f0, g_db, q):
    A = 10 ** (g_db / 40); w = 2 * np.pi * f0 / fs; a = np.sin(w) / (2 * q)
    return signal.lfilter([1 + a * A, -2 * np.cos(w), 1 - a * A], [1 + a / A, -2 * np.cos(w), 1 - a / A], x)


def calido(x, fs):
    """Filtro elegido (D3): saca el brillo metálico de los agudos."""
    y = signal.sosfiltfilt(signal.butter(4, 6500, fs=fs, output="sos"), x)
    y = _peq(_peq(y, fs, 3000, -5, 0.8), fs, 5500, -4, 1.5)
    return y.astype(np.float32)

import inference as inf

PASOS = 60  # pasos de difusión: menos = más rápido
CFG = 0.3


def main(ref_path, ckpt, cfg, puerto):
    args = SimpleNamespace(fp16=True, f0_condition=False, checkpoint=ckpt, config=cfg)
    model, semantic_fn, f0_fn, vocoder_fn, campplus_model, mel_fn, mel_fn_args = inf.load_models(args)
    dev = inf.device
    sr = mel_fn_args["sampling_rate"]  # 22050
    hop = 256
    max_ctx = sr // hop * 30
    ov_f = 16
    ov_w = ov_f * hop

    with torch.no_grad():
        ref = librosa.load(ref_path, sr=sr)[0][: sr * 25]
        ref = torch.tensor(ref).unsqueeze(0).float().to(dev)
        ref16 = torchaudio.functional.resample(ref, sr, 16000)
        S_ori = semantic_fn(ref16)
        mel2 = mel_fn(ref.float())
        feat2 = torchaudio.compliance.kaldi.fbank(ref16, num_mel_bins=80, dither=0, sample_frequency=16000)
        style2 = campplus_model((feat2 - feat2.mean(dim=0, keepdim=True)).unsqueeze(0))
        prompt, *_ = model.length_regulator(S_ori, ylens=torch.LongTensor([mel2.size(2)]).to(dev),
                                            n_quantizers=3, f0=None)
    candado = threading.Lock()

    @torch.no_grad()
    def convertir(audio, sr_in, pasos=PASOS, cfg_rate=CFG):
        if sr_in != sr:
            audio = librosa.resample(audio, orig_sr=sr_in, target_sr=sr)
        src = torch.tensor(audio).unsqueeze(0).float().to(dev)
        S_alt = semantic_fn(torchaudio.functional.resample(src, sr, 16000)[:, : 16000 * 30])
        mel = mel_fn(src)
        cond, *_ = model.length_regulator(S_alt, ylens=torch.LongTensor([mel.size(2)]).to(dev),
                                          n_quantizers=3, f0=None)
        win = max_ctx - mel2.size(2)
        hecho, partes, prev = 0, [], None
        while hecho < cond.size(1):
            trozo = cond[:, hecho: hecho + win]
            ultimo = hecho + win >= cond.size(1)
            cat = torch.cat([prompt, trozo], dim=1)
            with torch.autocast(device_type=dev.type, dtype=torch.float16):
                t = model.cfm.inference(cat, torch.LongTensor([cat.size(1)]).to(dev), mel2, style2, None,
                                        pasos, inference_cfg_rate=cfg_rate)[:, :, mel2.size(-1):]
            w = vocoder_fn(t.float()).squeeze().cpu().numpy()
            if prev is None and ultimo:
                partes.append(w)
                break
            if prev is None:
                partes.append(w[:-ov_w])
            else:
                cuerpo = w if ultimo else w[:-ov_w]
                partes.append(inf.crossfade(prev, cuerpo, ov_w))
            if ultimo:
                break
            prev = w[-ov_w:]
            hecho += t.size(2) - ov_f
        x = calido(np.concatenate(partes).astype(np.float32), sr)
        pico = float(np.abs(x).max()) if len(x) else 0.0
        return x / pico * 0.9 if pico > 0 else x

    convertir(np.random.randn(sr).astype(np.float32) * 0.01, sr)  # calentamiento

    class Manejador(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            sr_in = int(self.headers.get("X-SR", 24000))
            audio = np.frombuffer(self.rfile.read(n), np.float32).copy()
            with candado:
                x = convertir(audio, sr_in, int(self.headers.get("X-PASOS", PASOS)),
                              float(self.headers.get("X-CFG", CFG)))
            self.send_response(200)
            self.send_header("X-SR", str(sr))
            self.end_headers()
            self.wfile.write(x.tobytes())

    srv = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    print("LISTO", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]))
