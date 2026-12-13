<p align="center"><img src="docs/banner_en.jpg" width="100%" alt="VoxBridge: Your voice, without borders."></p>

<p align="center"><a href="README.md">Español</a> · <b>English</b></p>

<p align="center">
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-2b1a14?logo=windows&logoColor=white">
  <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-2b1a14?logo=python&logoColor=white">
  <img alt="Works offline" src="https://img.shields.io/badge/works-offline-ff6a3d">
  <img alt="8 languages" src="https://img.shields.io/badge/languages-8-e6bd6e">
  <img alt="GPL-3.0 license" src="https://img.shields.io/badge/license-GPL--3.0-2b1a14">
</p>

VoxBridge translates your **Teams, Zoom or Meet** calls live. You speak your language and the meeting hears you in theirs, with a natural voice or with your own. Whatever the others say reaches your headphones already translated.

**Everything runs on your PC.** It doesn't use the internet or send your voice to any server.

<p align="center"><img src="docs/capturas/inicio_en.png" width="900" alt="VoxBridge in a French meeting: you speak English and they hear you in French"></p>

## What it does

- **Live meeting:** you speak and listen, each side in its own language.
- **Listen only:** what the meeting says reaches you in your language. Your microphone isn't touched.
- **Speak only:** the meeting hears you in its language with a natural voice.
- **Text translator:** type, get the translation, and say it in the meeting if you want.
- **Your voice (optional):** instead of a stock voice, the meeting hears you in your own voice, in every language.
- **Three designs** to pick from in Settings: full window, colorful cards, or a small panel that stays on top of the meeting. Light and dark mode.

<p align="center">
  <img src="docs/capturas/tarjetas_en.png" width="620" alt="Cards design: tap one and it starts">
  <img src="docs/capturas/panel_en.png" width="250" alt="Small panel that stays on top of the meeting">
</p>

## Languages

Pick any pair of these 8 languages: yours in **I speak** and the meeting's in **The meeting is in**. For example, English and French, or Spanish and Japanese.

| Language | Hello | Voices |
|---|---|---|
| Spanish | Hola | Kokoro |
| English | Hello | Kokoro (several) |
| French | Bonjour | Kokoro |
| Portuguese | Olá | Kokoro |
| German | Hallo | Piper (Thorsten) |
| Chinese | 你好 | Kokoro + misaki |
| Japanese | こんにちは | Kokoro + misaki |
| Hindi | नमस्ते | Kokoro |

Japanese, Chinese and Hindi translate less accurately than the rest: short, clear sentences work best.

**The whole interface follows the language you speak.** Here in German, Japanese, Hindi and Chinese:

<p align="center"><img src="docs/capturas/idiomas.png" width="900" alt="VoxBridge in German, Japanese, Hindi and Chinese"></p>

## How it works

```mermaid
flowchart LR
    subgraph you [When you speak]
        direction LR
        A[Your microphone] --> B[Speech recognition<br>faster-whisper] --> C[Translation<br>Argos] --> D[Voice<br>Kokoro, Piper or yours] --> E[VB-CABLE] --> F[Teams, Zoom or Meet]
    end
    subgraph them [When the meeting speaks]
        direction LR
        G[Meeting audio] --> H[Speech recognition<br>faster-whisper] --> I[Translation<br>Argos] --> J[Voice in your language] --> K[Your headphones]
    end
```

**VB-CABLE** is a virtual microphone: in the meeting, pick "CABLE Output" as your microphone and your translated voice comes out there. Listening needs no setup in the meeting: VoxBridge hears whatever plays in your headphones.

<details>
<summary><b>More screenshots</b></summary>
<br>
<p align="center"><img src="docs/capturas/charla_en.png" width="860" alt="Conversation: what you said and what they said, with translations"></p>
<p align="center"><img src="docs/capturas/texto_en.png" width="860" alt="Text translator"></p>
<p align="center"><img src="docs/capturas/voces_en.png" width="860" alt="Choosing voices"></p>
<p align="center"><img src="docs/capturas/tarjetas_claro_en.png" width="860" alt="Cards design in light mode"></p>
</details>

## Requirements

- Windows 10 or 11.
- An NVIDIA graphics card, recommended: with one it translates in just over a second. It works without one, only slower.
- [VB-CABLE](https://vb-audio.com/Cable/) by VB-Audio. It isn't included in this repository: it's free from their site.
- About 8 GB of free space.

## Install from source

```powershell
git clone https://github.com/FW-MechBoy/VoxBridge.git
cd VoxBridge
py -3.12 -m venv .venv
.venv\Scripts\pip install -r requirements.txt
.venv\Scripts\python app.py
```

The first run downloads the speech, translation and voice models. After that it works offline.

To open it without a console window, use `VoxBridge.pyw`: you can make a shortcut to it with the `icono.ico` icon.

## Your own voice (optional)

It uses two engines. Each runs in its own environment as a local server that only listens on `127.0.0.1`.

**English and French: [Seed-VC](https://github.com/Plachtaa/seed-vc).** Converts the translated voice to your timbre.
1. Clone Seed-VC into the `seedvc/` folder and create its environment in `seedvc/env`.
2. Train it on recordings of yourself.
3. Put the model at `seedvc/runs/lucas/ft_model.pth`, next to its `config_dit_mel_seed_uvit_whisper_small_wavenet.yml`.
4. Put a recording of yourself, about 25 seconds long, at `seedvc/ref_lucas_25s.wav`.
5. Copy `seedvc/servidor_voz.py` from this repository into that folder.

**Spanish, Portuguese, German, Chinese, Japanese and Hindi: [Chatterbox Multilingual](https://github.com/resemble-ai/chatterbox).** Speaks directly in your voice from the same recording.
1. Create its environment in `voz_multi/env`.
2. Install what `voz_multi/requirements.txt` lists.

Once those files are in place, **"My voice"** shows up in the voice list. The first time you pick it, it takes a minute or two to load. While it loads the program waits: it never falls back to another voice.

> [!IMPORTANT]
> Only use your own voice, or the voice of someone who gave you permission.

## Build the installer

The installer carries every model inside, so the PC it's installed on doesn't need internet.

**1. Prepare the models folder** in `paquete/Instalador/contenido/datos/`:
- `whisper/`: the faster-whisper speech model.
- `kokoro/`: the Kokoro files. The program downloads them on first run to `%USERPROFILE%\.traductor-local\kokoro`.
- `argos/` and `voces/`: no need to copy them by hand, step 3 copies them from what you have installed.

**2. Add VB-CABLE (optional).** If you want the installer to install VB-CABLE too, download the official pack from their site and unzip it into `paquete/Instalador/VBCABLE_Driver_Pack46/`.

**3. Build and zip:**

```powershell
.venv\Scripts\pip install pyinstaller==6.22.3
cd paquete
..\.venv\Scripts\pyinstaller VoxBridge.spec
..\.venv\Scripts\pyinstaller --distpath inst_dist --workpath inst_build "Instalar VoxBridge.spec"
..\.venv\Scripts\python armar_voxbridge.py --zip
```

The installer doesn't ask for administrator rights, except to install VB-CABLE. The installer version doesn't include "My voice".

## Credits

VoxBridge builds on these projects, each under its own license:

- [faster-whisper](https://github.com/SYSTRAN/faster-whisper) (MIT): speech recognition.
- [Argos Translate](https://github.com/argosopentech/argos-translate) (MIT): translation. Each language package has its own license.
- [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) (Apache 2.0), with [kokoro-onnx](https://github.com/thewh1teagle/kokoro-onnx) (MIT): the voices.
- [misaki](https://github.com/hexgrad/misaki) (Apache 2.0): Chinese and Japanese pronunciation.
- [Piper](https://github.com/OHF-Voice/piper1-gpl) (GPL-3.0): the German voice. Thorsten voice by [Thorsten Müller](https://www.thorsten-voice.de/).
- [Seed-VC](https://github.com/Plachtaa/seed-vc) (GPL-3.0) and [Chatterbox](https://github.com/resemble-ai/chatterbox) (MIT): your voice.
- [VB-CABLE](https://vb-audio.com/Cable/) by VB-Audio: virtual microphone, installed separately.

## License

[GPL-3.0](LICENSE). It uses Piper and Seed-VC, which are GPL-3.0, so the whole project is too.
