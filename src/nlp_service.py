# src/nlp_service.py
from __future__ import annotations
from typing import List, Tuple
import spacy
from spacy.language import Language

class NlpService:
    " "
    def __init__(self, model_name: str = "es_core_news_sm") -> None:
        self.model_name = model_name
        self.nlp: Language = self._load_model(model_name)

    def _load_model(self, model_name: str) -> Language:
        try:
            return spacy.load(model_name)
        except OSError:
            # Intento de descarga automática si el modelo no está presente
            try:
                import spacy.cli
                spacy.cli.download(model_name)
                return spacy.load(model_name)
            except Exception as e:
                raise RuntimeError(
                    f"No pude cargar/descargar el modelo SpaCy '{model_name}': {e}"
                )

    def switch_model(self, model_name: str) -> str:
        "Cambia el modelo de SpaCy en caliente."
        self.nlp = self._load_model(model_name)
        self.model_name = model_name
        return self.model_name

    def analyze_tokens(self, text: str, max_tokens: int = 120) -> List[Tuple[str, str, str]]:
        " "
        doc = self.nlp(text)
        data = [(t.text, t.lemma_, t.pos_) for t in doc]
        return data[:max_tokens]

    def extract_entities(self, text: str) -> List[Tuple[str, str]]:
        "Devuelve entidades nombradas como (texto, etiqueta)."
        doc = self.nlp(text)
        return [(ent.text, ent.label_) for ent in doc.ents]

    def summarize(self, text: str) -> str:
        ""
        doc = self.nlp(text)
        sents = list(doc.sents)
        if not sents:
            return text
        top = sents[:3]  # primeras 3 oraciones
        return " ".join(sent.text.strip() for sent in top)
