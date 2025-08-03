"""
Path: src/nlp_service.py
"""

import time
import spacy

class NlpService:
    def __init__(self, model_name, debug=False):
        self.debug = bool(debug)
        if self.debug:
            print(f"[NlpService] Cargando modelo: {model_name} ...")
            t0 = time.time()
        self.nlp = spacy.load(model_name)
        if self.debug:
            ms = (time.time() - t0) * 1000
            print(f"[NlpService] Modelo cargado OK en {ms:.0f} ms")

    def analyze(self, text):
        if self.debug:
            print(f"[NlpService] analyze(): len(text)={len(text)}")
            t0 = time.time()

        doc = self.nlp(text)
        rows = [(t.text, t.lemma_, t.pos_) for t in doc]

        if self.debug:
            ms = (time.time() - t0) * 1000
            preview = rows[:5]  # muestra corta para no saturar
            print(f"[NlpService] analyze(): tokens={len(rows)} en {ms:.0f} ms")
            print(f"[NlpService] preview: {preview}")

        return rows
