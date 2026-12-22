# AI StudyMate

A study helper that will answer questions from uploaded PDFs and show the page
each answer came from. Built for the DevNest Gen AI internship.

## Status

Working now (week 1):

- Upload a PDF in a Streamlit page
- Extract its text page by page with PyMuPDF, keeping page numbers
- Warnings for pages with no text, and errors for damaged or locked PDFs
- A script that checks the Groq API key

Planned: chunking, embeddings, document Q&A with citations, summaries, quizzes,
flashcards and progress tracking. See the
[planning report and architecture diagram](docs/planning-report.md).

## Setup

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # Windows: copy .env.example .env
```

Get a free key from https://console.groq.com/keys and put it in `.env`.
Git ignores `.env`, so the key is not uploaded.

## Run

```bash
python test_llm.py        # does the AI reply?
streamlit run app.py      # open the upload page
python -m pytest tests    # run the tests
```

## Files

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit upload page |
| `pdf_extractor.py` | PDF text extraction with page numbers |
| `test_llm.py` | Groq API key check |
| `tests/` | Tests for the extractor |
| `docs/planning-report.md` | Plan and architecture diagram |
