"""Servidor local de "tu voz" para portugués, alemán, chino, japonés e hindi (Chatterbox multilingüe).

Habla directo con tu voz, sin voz base intermedia. Solo escucha en 127.0.0.1.
Uso: python servidor_multi.py <referencia.wav> <puerto>
POST: cuerpo = texto UTF-8, cabecera X-IDIOMA = pt|de|zh|ja|hi. Respuesta: audio float32 mono + cabecera X-SR.
"""
import sys
import threading
import warnings
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

warnings.filterwarnings("ignore")

import numpy as np
import torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS

# cfg, temperatura: los del hindi que elegiste; en 20 frases de prueba fueron los que menos palabras inventaron
AJUSTES = {"pt": (0.3, 0.4), "de": (0.3, 0.4), "zh": (0.3, 0.4), "ja": (0.3, 0.4), "hi": (0.3, 0.4), "es": (0.3, 0.4)}


def main(ref, puerto):
    m = ChatterboxMultilingualTTS.from_pretrained(device="cuda" if torch.cuda.is_available() else "cpu")
    m.prepare_conditionals(ref, exaggeration=0.5)
    candado = threading.Lock()

    def decir(texto, idioma):
        cfg, temp = AJUSTES.get(idioma, (0.3, 0.6))
        with candado, torch.no_grad():
            wav = m.generate(texto, language_id=idioma, exaggeration=0.5, cfg_weight=cfg, temperature=temp)
        x = wav.squeeze().float().cpu().numpy()
        pico = float(np.abs(x).max()) if len(x) else 0.0
        return (x / pico * 0.9 if pico > 0 else x).astype(np.float32)

    decir("Olá.", "pt")  # calentamiento

    class Manejador(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def do_GET(self):
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")

        def do_POST(self):
            n = int(self.headers.get("Content-Length", 0))
            texto = self.rfile.read(n).decode("utf-8")
            x = decir(texto, self.headers.get("X-IDIOMA", "pt"))
            self.send_response(200)
            self.send_header("X-SR", str(m.sr))
            self.end_headers()
            self.wfile.write(x.tobytes())

    srv = ThreadingHTTPServer(("127.0.0.1", puerto), Manejador)
    print("LISTO", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
