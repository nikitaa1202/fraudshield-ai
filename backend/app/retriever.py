"""The "R" in RAG: find the parts of our guide that fit an alert."""
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

GUIDE_FILE = Path(__file__).resolve().parents[2] / "docs" / "review_guide.md"


def load_sections() -> list[str]:
    """Split the guide into one piece per '## ' heading."""
    text = GUIDE_FILE.read_text(encoding="utf-8")
    return [part.strip() for part in text.split("\n## ")[1:]]


def search(question: str, top_k: int = 3) -> list[str]:
    """Return the sections that share the most important words with the question."""
    sections = load_sections()
    vectorizer = TfidfVectorizer(stop_words="english")
    section_vectors = vectorizer.fit_transform(sections)
    scores = cosine_similarity(vectorizer.transform([question]), section_vectors)[0]
    best = scores.argsort()[::-1][:top_k]
    return [sections[i] for i in best if scores[i] > 0]


if __name__ == "__main__":
    for section in search("large amount online shopping_net payment at night"):
        print("-", section.splitlines()[0])
