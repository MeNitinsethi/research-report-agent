"""Research Report Agent: topic -> outline -> drafted sections -> markdown.

Original code. Drafts only from a local corpus so every claim is traceable.
Stdlib only (numpy is allowed by the project rules but not needed here).
"""
from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

STOPWORDS = {
    "the", "a", "an", "and", "or", "of", "in", "on", "for", "to", "is",
    "are", "with", "by", "how", "what", "why", "does", "do", "from",
}
SECTION_THEMES = ["Background", "Key Findings", "Applications", "Challenges", "Outlook"]


@dataclass(frozen=True)
class Document:
    title: str
    source: str
    text: str


DEFAULT_CORPUS = [
    Document("Machine Learning Basics", "Local notes: ML foundations",
             "Machine learning lets models learn patterns from data instead of "
             "hand-written rules. Supervised learning uses labelled examples, "
             "while unsupervised learning finds structure without labels. "
             "Common applications include classification, regression and "
             "recommendation systems. Overfitting is the central challenge: a "
             "model can memorise training data and fail on new examples. "
             "Careful validation on held-out data is how practitioners judge "
             "whether a model will generalise."),
    Document("Machine Learning in Healthcare", "Local notes: healthcare AI",
             "In healthcare, machine learning supports medical imaging, risk "
             "prediction and patient triage. Studies report that models can "
             "match specialist accuracy on narrow imaging tasks. Practical "
             "applications include screening, discharge planning and "
             "appointment no-show prediction. Models must be validated on "
             "local patient populations before clinical use, and clinicians "
             "keep final decision authority. The outlook depends on data "
             "governance, clinician trust and prospective trials."),
    Document("Data Quality in ML", "Local notes: data engineering",
             "Machine learning quality depends on data quality. Missing "
             "values, label errors and distribution shift quietly degrade "
             "healthcare and finance models. Teams apply data checks at "
             "ingestion so broken feeds fail loudly, not silently. The hard "
             "challenge is that quality problems often appear only after "
             "deployment. Monitoring is therefore part of the system, not "
             "an extra."),
    Document("Renewable Energy Storage", "Local notes: energy",
             "Battery storage smooths renewable energy supply. Grid "
             "operators use forecasting models to decide when to charge and "
             "discharge. Storage helps integrate solar and wind at scale. "
             "Degradation and cost remain the main challenges. Cheaper "
             "chemistries are expected to widen adoption."),
    Document("Explainable AI", "Local notes: responsible AI",
             "Explainable AI methods show which inputs drove a prediction. "
             "Feature-attribution scores are the most common explanation "
             "technique in practice. In healthcare and lending, explanations "
             "help reviewers challenge a machine learning model before it "
             "affects people. Explanations can themselves mislead when they "
             "are unstable. Regulators increasingly expect documented, "
             "testable explanations."),
    Document("ML Operations", "Local notes: MLOps",
             "Machine learning operations covers deployment, monitoring and "
             "retraining. Drift detection compares live data with training "
             "data and alerts owners when behaviour changes. Teams automate "
             "retraining pipelines so updates are routine, not heroic. "
             "Silent data changes are the most common production failure. "
             "Mature teams treat models as products with owners and "
             "service-level objectives."),
]


def tokenize(text: str) -> list[str]:
    """Lowercase word tokens with stopwords removed."""
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]


def score_document(topic_tokens: list[str], doc: Document, idf: dict = None) -> float:
    """IDF-weighted term overlap: rare topic words count more than common
    ones, and title matches count double. This is why 'healthcare' pulls
    the healthcare document above a generic machine-learning document."""
    counts = Counter(tokenize(doc.text))
    title_tokens = set(tokenize(doc.title))
    score = 0.0
    for token in topic_tokens:
        weight = (idf or {}).get(token, 1.0)
        score += weight * counts.get(token, 0)
        if token in title_tokens:
            score += 2.0 * weight
    return score


def retrieve(topic: str, corpus=DEFAULT_CORPUS, top_k: int = 4):
    """Return [(document, score)] for the most relevant documents."""
    if not topic or not topic.strip():
        raise ValueError("topic must not be empty")
    tokens = tokenize(topic)
    n_docs = max(len(corpus), 1)
    idf = {}
    for token in set(tokens):
        containing = sum(1 for d in corpus
                         if token in tokenize(d.text) or token in tokenize(d.title))
        idf[token] = 1.0 + math.log((n_docs + 1) / (containing + 1))
    scored = [(doc, score_document(tokens, doc, idf)) for doc in corpus]
    scored = [(d, s) for d, s in scored if s > 0]
    scored.sort(key=lambda pair: pair[1], reverse=True)
    return scored[:top_k]


def make_outline(topic: str, retrieved) -> list[str]:
    """Outline = fixed research themes, kept only if we have material."""
    if not retrieved:
        return ["Background", "Outlook"]
    return list(SECTION_THEMES)


def _sentences(text: str) -> list[str]:
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def draft_section(theme: str, retrieved, ref_index: dict) -> str:
    """Draft one section by stitching source sentences with citations.

    Different themes pull different sentence positions so sections do not
    repeat each other verbatim: Background takes openers, Key Findings the
    middle, and so on (wrapping around when a document is short).
    """
    offset = SECTION_THEMES.index(theme) if theme in SECTION_THEMES else 0
    lines = []
    for doc, _score in retrieved:
        sentences = _sentences(doc.text)
        if not sentences:
            continue
        sentence = sentences[offset % len(sentences)]
        lines.append(f"{sentence} [{ref_index[doc.title]}]")
    if not lines:
        return "No local source material was found for this section yet."
    return " ".join(lines)


def build_report(topic: str, corpus=DEFAULT_CORPUS, top_k: int = 4) -> str:
    """Build the full markdown report with a numbered reference list."""
    retrieved = retrieve(topic, corpus, top_k=top_k)
    ref_index = {doc.title: i + 1 for i, (doc, _s) in enumerate(retrieved)}
    outline = make_outline(topic, retrieved)
    parts = [f"# Research Report: {topic.strip().title()}", "",
             f"*Drafted offline from {len(retrieved)} local source(s). "
             "Every claim carries a reference number.*", ""]
    parts.append("## Outline")
    parts += [f"{i + 1}. {theme}" for i, theme in enumerate(outline)]
    parts.append("")
    for theme in outline:
        parts.append(f"## {theme}")
        parts.append(draft_section(theme, retrieved, ref_index))
        parts.append("")
    parts.append("## References")
    if retrieved:
        for doc, _s in retrieved:
            parts.append(f"[{ref_index[doc.title]}] {doc.title} — {doc.source}")
    else:
        parts.append("No matching local sources. Add documents to the corpus and re-run.")
    return "\n".join(parts) + "\n"


def coverage(topic: str, corpus=DEFAULT_CORPUS) -> dict:
    """Simple quality numbers: sources used and report length."""
    retrieved = retrieve(topic, corpus)
    report = build_report(topic, corpus)
    return {"sources_used": len(retrieved),
            "report_words": len(report.split()),
            "citations": report.count("]") - 0}
