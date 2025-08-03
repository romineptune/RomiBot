# RomiBot

Bot de Telegram minimalista con **POO**:

* **Texto** ➜ análisis con **SpaCy** (tokens → lema | POS).
* **Voz** (nota de voz o audio) ➜ **transcripción** con **faster-whisper** y luego análisis con SpaCy.

> Diseño **simple primero**: sin frameworks extra, sin ORMs. Toda la lógica en clases:
>
> * `NlpService`: NLP con SpaCy
> * `SpeechService`: STT con faster-whisper
> * `TelegramBot`: orquestación y handlers

---

## 📁 Estructura

```
RomiBot/
├─ run.py
├─ .env                  # no se versiona
├─ src/
│  ├─ __init__.py
│  ├─ nlp_service.py     # SpaCy: carga modelo + analyze(text)
│  ├─ speech_service.py  # faster-whisper: transcribe(audio_path)
│  └─ telegram_bot.py    # Bot: /start, texto, voz (y audio opcional)
└─ requirements.txt      # (opcional)
```

---

## ✅ Requisitos

* **Python 3.12** (idealmente instalado desde python.org, no Microsoft Store)
* **FFmpeg** en el `PATH` (decodifica OGG/Opus/MP3)
* Acceso a Internet (primera vez descarga modelos)

### Crear y usar un entorno virtual en ruta corta (recomendado)

Para evitar problemas de rutas largas (OneDrive):

```powershell
# Crear venv
mkdir C:\venv
py -3.12 -m venv C:\venv\romibot
C:\venv\romibot\Scripts\Activate.ps1

# Actualizar instalador
python -m pip install -U pip setuptools wheel
```

### Instalar dependencias

```powershell
# Telegram + SpaCy + dotenv
pip install python-telegram-bot==20.6 spacy python-dotenv

# faster-whisper (sin PyTorch) + motor CT2
pip install faster-whisper==1.0.3 ctranslate2==4.5.0

# Modelo de SpaCy (español)
python -m spacy download es_core_news_sm

# FFmpeg (si no lo tenés)
winget install --id=Gyan.FFmpeg
# luego abrí una nueva consola o reconectá tu terminal
ffmpeg -version
```

> La primera vez que uses **faster-whisper** descargará el modelo (p.ej. *medium* \~1.5 GB).

---

## 🔐 Variables de entorno (.env)

Crea un archivo **`.env`** en la raíz:

```env
# Telegram
BOT_TOKEN=123456789:AAAA...tu_token

# SpaCy
SPACY_MODEL=es_core_news_sm

# Voz (faster-whisper)
# Elegí uno: tiny | base | small | medium | large-v3   (o una ruta local)
WHISPER_MODEL=medium
# WHISPER_MODEL_PATH=C:/models/fwhisper/medium  # (opcional) ruta local en vez de nombre
WHISPER_COMPUTE_TYPE=int8_float32               # float32 | int8_float32 | int8

# Debug opcional
NLP_DEBUG=0
SPEECH_DEBUG=0

# VAD (Voice Activity Detection) — requiere onnxruntime si vale 1
SPEECH_USE_VAD=0
```

> **Tip:** No subas `.env` al repo. Agregalo al `.gitignore`.

---

## ▶️ Ejecutar

```powershell
# Activar venv si corresponde
C:\venv\romibot\Scripts\Activate.ps1

# Desde la carpeta del proyecto
python run.py
```

En consola deberías ver:

```
(Aviso) Voz habilitada
Bot corriendo con polling…
```

Ahora hablale a tu bot en Telegram.

---

## 🧪 Uso

* **/start** — Mensaje de bienvenida.
* **Mensaje de texto** — Respuesta con líneas tipo:

  ```
  - Hola → hola | INTJ
  - mundo → mundo | NOUN
  ```
* **Nota de voz** (o **audio**) — El bot:

  1. Transcribe con faster-whisper
  2. Envía la transcripción
  3. Devuelve análisis SpaCy del texto transcripto

> La transcripción puede tardar si usás `medium` o `large-v3` en CPU.
> Para pruebas rápidas, usá `WHISPER_MODEL=small` o `base`.

---

## ⚙️ Configuración y performance

* **Modelo de voz**:

  * `small`/`base`: más rápido, menor calidad.
  * `medium`: buen equilibrio (≈1.5 GB).
  * `large-v3`: máxima calidad (≈3 GB), más lento y más RAM.

* **Compute type** (CPU):

  * `int8_float32`: **recomendado** (balance).
  * `float32`: máxima calidad (más lento, más RAM).
  * `int8`: más rápido (baja algo la calidad).

* **Ruta local de modelos**: evitá OneDrive y symlinks en cache.

  * Podés predescargar con `huggingface_hub` a `C:\models\...` y usar `WHISPER_MODEL_PATH`.

* **VAD** (Voice Activity Detection):

  * Mejora cortes/silencios, pero requiere **`onnxruntime`**.
  * Si querés activarlo: `pip install onnxruntime` y `SPEECH_USE_VAD=1`.
  * Default del proyecto: **desactivado** para simplificar instalación.

* **Debug**:

  * `NLP_DEBUG=1` muestra tiempos y preview en `NlpService`.
  * `SPEECH_DEBUG=1` muestra tiempos, idioma detectado y preview en `SpeechService`.

---

## 🧱 Arquitectura (POO simple)

* **`src/nlp_service.py`**

  * Carga `SPACY_MODEL` y expone `analyze(text)`.
  * Con `NLP_DEBUG=1`, imprime tiempos y primer preview.

* **`src/speech_service.py`**

  * Construye `WhisperModel` con `WHISPER_MODEL`/`WHISPER_MODEL_PATH`.
  * `transcribe(audio_path)` devuelve el texto.
  * `SPEECH_USE_VAD=0/1` activa/desactiva VAD (si 1 → instalar `onnxruntime`).
  * Con `SPEECH_DEBUG=1`, imprime tiempos, idioma, duración y preview.

* **`src/telegram_bot.py`**

  * Registra handlers:

    * `/start`
    * **Texto**: `on_text` ➜ `_analyze_and_reply`
    * **Voz**: `on_voice` (descarga, transcribe, responde transcripción y analiza)
    * **Audio** (opcional): `on_audio` (similar a voz)
  * Método reutilizable `_analyze_and_reply(update, text)` para evitar duplicaciones.
  * Manejo de errores comunes y mensajes de estado.

---

## 🧰 Solución de problemas

**1) `telegram.error.InvalidToken`**

* Token mal copiado (debe tener **un solo `:`**).
* Regenerá el token en **@BotFather** y actualizá `.env`.

**2) “FFmpeg no está instalado o no está en el PATH”**

* Verificá: `ffmpeg -version`.
* Instalá: `winget install --id=Gyan.FFmpeg` y abrí una nueva consola.

**3) `Applying the VAD filter requires the onnxruntime package`**

* O instalás: `pip install onnxruntime`
* O **desactivás VAD**: `SPEECH_USE_VAD=0` (default ya viene así).

**4) Descargas lentas de modelos**

* Primera vez puede tardar (1.5–3 GB).
* Usá `small/base` para probar rápido.
* Para evitar symlinks en cache de Hugging Face:

  * Activá **Developer Mode** en Windows o
  * Usá una **ruta local** (`WHISPER_MODEL_PATH=C:/models/...`) con `local_dir_use_symlinks=False`.

**5) OneDrive / rutas largas**

* Usá un venv en ruta corta: `C:\venv\romibot`.
* Evitá instalar paquetes pesados en rutas profundas.

---

## 🧪 Comandos útiles (PowerShell)

Ver Python y pip activos:

```powershell
python -c "import sys; print(sys.executable)"
pip --version
```

Probar carga del modelo de voz:

```powershell
python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8_float32'); print('OK')"
```
