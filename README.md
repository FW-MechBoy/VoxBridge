<p align="center"><img src="docs/capturas/inicio.png" width="760" alt="Pantalla de inicio de VoxBridge"></p>

<h1 align="center">VoxBridge</h1>
<p align="center"><b>Tu voz, sin fronteras.</b><br>Un puente entre voces y culturas.</p>

VoxBridge traduce tus reuniones en vivo. Hablás en tu idioma y en Teams, Zoom o Meet te escuchan en el idioma de la reunión. Lo que dicen los demás te llega en tu idioma a los auriculares.

**Todo corre en tu PC.** No usa internet ni manda tu voz a ningún servidor.

## Idiomas

Elegís cualquier par entre estos 8 idiomas: en **Yo hablo en** el tuyo y en **La reunión es en** el de la reunión (por ejemplo, inglés y francés). Toda la pantalla del programa sale en el idioma en que hablás.

| Idioma | Saludo | Voces |
|---|---|---|
| Español | Hola | Kokoro |
| Inglés | Hello | Kokoro (varias) |
| Francés | Bonjour | Kokoro |
| Portugués | Olá | Kokoro |
| Alemán | Hallo | Piper (Thorsten) |
| Chino | 你好 | Kokoro + misaki |
| Japonés | こんにちは | Kokoro + misaki |
| Hindi | नमस्ते | Kokoro |

Japonés, chino e hindi traducen peor que el resto: conviene usar frases cortas y claras.

## Qué hace

- **Reunión en vivo:** hablás y escuchás, cada uno en su idioma.
- **Solo escuchar:** lo que dicen en la reunión te llega en tu idioma.
- **Solo hablar:** te escuchan en el idioma de la reunión con una voz natural.
- **Traductor de texto:** escribís, se traduce, y si querés se dice en la reunión.
- **Tu voz (opcional):** en vez de una voz genérica, la reunión te escucha con tu propia voz, en todos los idiomas.
- **Tres diseños** para elegir en Ajustes → Diseño: pantalla completa, tarjetas o un panel chico que queda arriba de la reunión.

<p align="center">
  <img src="docs/capturas/tarjetas.png" width="560" alt="Diseño de tarjetas">
  <img src="docs/capturas/panel.png" width="220" alt="Panel chico sobre la reunión">
</p>

## Cómo funciona

```
tu micrófono → oído (faster-whisper) → traducción (Argos) → voz (Kokoro / Piper) → VB-CABLE → Teams/Zoom/Meet
la reunión   → oído (faster-whisper) → traducción (Argos) → voz en español    → tus auriculares
```

**VB-CABLE** es un micrófono virtual: en la reunión elegís "CABLE Output" como micrófono y ahí sale tu voz traducida.

## Requisitos

- Windows 10 u 11.
- Una placa NVIDIA, recomendada: con ella traduce en poco más de un segundo. Sin placa anda, pero más lento.
- [VB-CABLE](https://vb-audio.com/Cable/) de VB-Audio. No viene en este repositorio: es gratis, se baja de su página.
- Unos 8 GB libres.

## Instalar desde el código

```powershell
git clone https://github.com/FW-MechBoy/VoxBridge.git
cd VoxBridge
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python app.py
```

La primera vez baja solo los modelos de oído, traducción y voces. Después anda sin internet.

Para abrirlo sin ventana negra, usá `VoxBridge.pyw`: podés hacerle un acceso directo con el ícono `icono.ico`.

## Tu propia voz (opcional)

Usa dos motores. Cada uno corre en su propio entorno y como un servidor local que solo escucha en `127.0.0.1`.

**Inglés y francés: [Seed-VC](https://github.com/Plachtaa/seed-vc).** Convierte la voz traducida a tu timbre.
1. Cloná Seed-VC dentro de la carpeta `seedvc/` y creá su entorno en `seedvc/env`.
2. Entrenalo con grabaciones tuyas.
3. Dejá el modelo en `seedvc/runs/lucas/ft_model.pth`, junto a su `config_dit_mel_seed_uvit_whisper_small_wavenet.yml`.
4. Dejá una grabación tuya de unos 25 segundos en `seedvc/ref_lucas_25s.wav`.
5. Copiá `seedvc/servidor_voz.py` de este repositorio dentro de esa carpeta.

**Portugués, alemán, chino, japonés e hindi: [Chatterbox multilingüe](https://github.com/resemble-ai/chatterbox).** Habla directo con tu voz a partir de la misma grabación.
1. Creá el entorno en `voz_multi/env`.
2. Instalá lo que dice `voz_multi/requirements.txt`.

Cuando esos archivos están, aparece **"Mi voz"** en la lista de voces. La primera vez que la elegís tarda uno o dos minutos en cargar. Mientras carga, el programa espera: nunca habla con otra voz.

> Usá solamente tu propia voz, o la de alguien que te dio permiso.

## Armar el instalador

El instalador lleva todos los modelos adentro, así que la PC donde se instala no necesita internet.

**1. Prepará la carpeta de modelos** en `paquete/Instalador/contenido/datos/`:
- `whisper/`: el modelo de oído de faster-whisper.
- `kokoro/`: los archivos de Kokoro. Los baja el programa la primera vez y quedan en `%USERPROFILE%\.traductor-local\kokoro`.
- `argos/` y `voces/`: no hace falta copiarlos a mano, los copia el paso 3 a partir de lo que tengas instalado.

**2. Agregá VB-CABLE (opcional).** Si querés que el instalador también instale VB-CABLE, bajá el paquete oficial de su página y descomprimilo en `paquete/Instalador/VBCABLE_Driver_Pack46/`.

**3. Compilá y armá el zip:**

```powershell
.venv\Scripts\pip install pyinstaller==6.22.3
cd paquete
..\.venv\Scripts\pyinstaller VoxBridge.spec
..\.venv\Scripts\pyinstaller --distpath inst_dist --workpath inst_build "Instalar VoxBridge.spec"
..\.venv\Scripts\python armar_voxbridge.py --zip
```

El instalador no pide permisos de administrador, salvo para instalar VB-CABLE. La versión del instalador no incluye "Mi voz".

## Créditos

VoxBridge se apoya en estos proyectos, cada uno con su licencia:

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT): el oído.
- [Argos Translate](https://github.com/argosopentech/argos-translate) (MIT): la traducción. Cada paquete de idioma tiene su propia licencia.
- [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0), con [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT): las voces.
- [misaki](https://github.com/hexgrad/misaki) (Apache 2.0): pronunciación de chino y japonés.
- [Piper](https://github.com/OHF-Voice/piper1-gpl) (GPL-3.0): la voz en alemán. Voz Thorsten de [Thorsten Müller](https://www.thorsten-voice.de/).
- [Seed-VC](https://github.com/Plachtaa/seed-vc) (GPL-3.0) y [Chatterbox](https://github.com/resemble-ai/chatterbox) (MIT): tu voz.
- [VB-CABLE](https://vb-audio.com/Cable/) de VB-Audio: micrófono virtual, se instala aparte.

## Licencia

[GPL-3.0](LICENSE). Usa Piper y Seed-VC, que son GPL-3.0, así que el conjunto también lo es.

---

**English:** VoxBridge is an offline, real-time meeting translator for Windows. Pick any pair of 8 languages (Spanish, English, French, Portuguese, German, Chinese, Japanese, Hindi): you speak yours and the meeting hears you in its language, optionally in your own cloned voice. Everything the meeting says comes back to you in your language, and the whole interface follows your language too. It runs fully on your PC with faster-whisper, Argos Translate, Kokoro and Piper, and uses VB-CABLE as a virtual microphone.
