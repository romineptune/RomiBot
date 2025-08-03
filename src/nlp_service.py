"""
Path: src/nlp_service.py
"""

import spacy

class NlpService:
    def __init__(self, model_name="es_core_news_sm"):
        self.nlp = spacy.load(model_name)

    def analyze(self, text):
        doc = self.nlp(text)
        return [(t.text, t.lemma_, t.pos_) for t in doc]
