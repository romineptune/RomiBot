"""
Path: src/speech_service.py
"""

import time
from faster_whisper import WhisperModel

class SpeechService:
    def __init__(self, model_name="large-v3", device="cpu", compute_type="float32", language="es", debug=False):
        """
        device: "cpu" | "cuda"
        compute_type en CPU:
          - "float32" = máxima calidad (más lento, más RAM)
          - "int8_float32" = buen balance
          - "int8" = más rápido, menor calidad
        """
        self.language = language
        self.debug = bool(debug)

        if self.debug:
            print(f"[SpeechService] Cargando Whisper model={model_name} device={device} compute={compute_type} lang={language} ...")
            t0 = time.time()

        self.model = WhisperModel(model_name, device=device, compute_type=compute_type)

        if self.debug:
            ms = (time.time() - t0) * 1000
            print(f"[SpeechService] Modelo cargado OK en {ms:.0f} ms")

    def transcribe(self, audio_path):
        if self.debug:
            print(f"[SpeechService] transcribe(): archivo='{audio_path}'")
            t0 = time.time()

        segments, info = self.model.transcribe(
            audio_path,
            language=self.language,
            task="transcribe",
            vad_filter=False
                )

        texts = []
        seg_count = 0
        for seg in segments:
            seg_count += 1
            if seg.text:
                texts.append(seg.text.strip())

        text = " ".join(texts).strip()

        if self.debug:
            ms = (time.time() - t0) * 1000
            # Algunos campos útiles de 'info': duration, language, language_probability
            lang = getattr(info, "language", self.language)
            lang_p = getattr(info, "language_probability", None)
            dur = getattr(info, "duration", None)
            preview = text[:120].replace("\n", " ") + ("..." if len(text) > 120 else "")
            print(f"[SpeechService] transcribe(): tiempo={ms:.0f} ms | segs={seg_count} | dur={dur} s | lang={lang} (p={lang_p})")
            print(f"[SpeechService] preview: {preview}")

        return text
