# AI StudyMate

A study helper that will answer questions from uploaded PDFs and show the page
each answer came from. Built for the DevNest Gen AI internship.

## Status

Working now:

- Upload and process a PDF, with its text extracted page by page (PyMuPDF)
- Warnings for pages with no text, and errors for damaged or locked PDFs
- Streamlit interface: sidebar, Chat Q&A, Summary, Quiz and Progress tabs
- Quiz marking, with scores added to the progress tab until the page is reloaded
- A script that checks the Groq API key

Placeholder for now: chat answers and their source pages, summaries, quiz
questions and starting progress scores. They come from `sample_data.py`, not from
the uploaded PDF.

Planned: chunking, embeddings, retrieval, real AI answers with citations,
flashcards and saved progress. See the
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
streamlit run app.py      # open the app
python -m pytest tests    # run the tests
```

## Files

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit interface |
| `quiz.py` | Quiz marking and weak topic calculation |
| `sample_data.py` | Placeholder content for the interface |
| `pdf_extractor.py` | PDF text extraction with page numbers |
| `test_llm.py` | Groq API key check |
| `tests/` | Tests for the extractor, quiz and interface |
| `docs/planning-report.md` | Plan and architecture diagram |
