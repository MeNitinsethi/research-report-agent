# Research Report Agent

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/MeNitinsethi/research-report-agent/blob/main/notebook.ipynb)

Topic in, structured markdown report out — drafted only from a local corpus, with references.

## The story, in plain words

Imagine a research assistant who never invents sources. You give a topic, it searches a folder of trusted notes you already own, builds an outline, drafts each section from what it found, and hands back a report where every claim points to a numbered reference. That is this project: a small, offline, rule-based version of the research-agent pattern used inside companies.

## Why this is used

Teams drown in scattered notes, PDFs and wiki pages. A research agent turns that pile into a first draft a human can edit, instead of starting from a blank page. Because it only drafts from the local corpus, a reviewer can trace every sentence back to a source.

## Where else this pattern is usable

Internal knowledge bases, market-research first drafts, compliance evidence packs, student literature reviews, product documentation, and any workflow where 'show me your source' matters more than fluent guessing.

## How Nitin can explain he worked on it

> "I built a retrieval-and-drafting pipeline: IDF-weighted scoring over a local corpus, outline generation from the retrieved themes, section drafting with citation markers, and a coverage check. I deliberately kept it offline and source-grounded so the output is auditable — the same design concern I apply to enterprise AI work."

## Architecture

Topic -> tokenise -> score corpus documents (term overlap) -> retrieve top-k -> outline from section themes -> draft each section from retrieved sentences -> attach [n] citations -> markdown report + reference list. No network, no paid APIs.

```text
src/report_agent.py   core logic (original code, stdlib + numpy only)
src/demo.py            runnable demo, offline, no paid APIs
tests/                 unittest suite (run it below)
notebook.ipynb         guided walkthrough with numbers and charts
```

## Run it

```bash
pip install -r requirements.txt
python src/demo.py
python -m unittest discover -s tests -v
```

Everything runs offline. There are no API keys, no network calls and no
paid services. Open `notebook.ipynb` for the explained walkthrough.

## Inspiration credit

Inspired by the project list in the Instagram series **'30 AI Projects'**
by **@jaggs.hq**, credited here as a reference for the idea only. All code,
text and data in this repository are original and written from scratch;
no third-party code was copied.
