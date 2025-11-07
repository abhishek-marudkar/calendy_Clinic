# app/faq/rag_service.py
import json
from pathlib import Path
from typing import List, Optional
import os

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Optional OpenAI
try:
    import openai
except Exception:
    openai = None

class FAQRAGService:
    def __init__(self, faq_path: str, openai_api_key: Optional[str] = None, top_k: int = 3):
        self.faq_path = Path(faq_path)
        self.top_k = top_k
        self.docs = []          # list of texts ("question. answer")
        self.metadatas = []     # original items
        self._vectorizer = None
        self._doc_vectors = None
        self._load_faq()
        self.openai_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if self.openai_key and openai is not None:
            openai.api_key = self.openai_key

    def _load_faq(self):
        if not self.faq_path.exists():
            raise FileNotFoundError(f"FAQ file not found: {self.faq_path}")
        data = json.loads(self.faq_path.read_text(encoding="utf-8"))
        for item in data:
            q = item.get("question", "")
            a = item.get("answer", "")
            text = f"{q.strip()} . {a.strip()}"
            self.docs.append(text)
            self.metadatas.append(item)
        # build tf-idf
        self._vectorizer = TfidfVectorizer(stop_words="english")
        if self.docs:
            self._doc_vectors = self._vectorizer.fit_transform(self.docs)
        else:
            self._doc_vectors = None

    def retrieve_contexts(self, question: str) -> List[str]:
        """Return top-k matching doc texts (question + answer)."""
        if not self.docs or self._doc_vectors is None:
            return []
        q_vec = self._vectorizer.transform([question])
        sims = cosine_similarity(q_vec, self._doc_vectors)[0]
        top_idx = sims.argsort()[::-1][: self.top_k]
        contexts = [self.docs[i] for i in top_idx if sims[i] > 0 or True]  # include even low matches
        return contexts

    def generate_answer(self, question: str) -> str:
        """Generate answer using retrieved context. Use OpenAI if key present; else fallback mock."""
        contexts = self.retrieve_contexts(question)
        context_text = "\n\n".join(contexts) if contexts else ""

        system = "You are a helpful clinic assistant. Use only the provided context to answer; if unsure, say you are not sure and advise contacting the clinic."
        prompt = f"Context:\n{context_text}\n\nQuestion: {question}\nAnswer:"
        # If OpenAI available and key provided — call it
        if self.openai_key and openai is not None:
            try:
                response = openai.ChatCompletion.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.0,
                    max_tokens=300
                )
                ans = response.choices[0].message.content.strip()
                return ans
            except Exception as e:
                # fall through to mock if OpenAI call fails
                print("OpenAI call failed:", e)

        # MOCK fallback (deterministic)
        ql = question.lower()
        simple_map = {
            "where": "The clinic is at 123 Health Street, Pune.",
            "location": "The clinic is at 123 Health Street, Pune.",
            "hours": "We are open Monday to Saturday, 9:00 AM to 5:00 PM.",
            "parking": "Yes — free on-site parking is available for patients.",
            "book": "You can book via our website or call +91-9876543210."
        }
        for k, v in simple_map.items():
            if k in ql:
                return v
        # fallback to using best context answer: return the answer portion if present
        if contexts:
            # try to extract answer part from "question . answer"
            best = contexts[0]
            parts = best.split(" . ")
            if len(parts) >= 2:
                return parts[-1].strip()
            return best
        return "I'm not sure — please contact the clinic for accurate information."
