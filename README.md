# AI StudyMate

A study helper that will answer questions from uploaded PDFs and show the page
each answer came from. Built for the DevNest Gen AI internship.

## Status

Working now:

- Upload and process a PDF, with its text extracted page by page (PyMuPDF)
- Chunking: each page is split into overlapping 80-word chunks with its page number
- Embeddings: chunks become vectors with the free `all-MiniLM-L6-v2` model, run locally
- Vector database: chunks are stored in ChromaDB in `data/chroma` and can be searched
- Warnings for pages with no text, and errors for damaged or locked PDFs
- Streamlit interface: sidebar, Chat Q&A, Summary, Quiz and Progress tabs
- Quiz marking, with scores added to the progress tab until the page is reloaded
- A script that checks the Groq API key

Placeholder for now: chat answers and their source pages, summaries, quiz
questions and starting progress scores. They come from `sample_data.py`, not from
the uploaded PDF.

Planned: real AI answers from the stored chunks with citations, flashcards and
saved progress. See the
[planning report and architecture diagram](docs/planning-report.md).

## Setup

Use Python 3.12, 3.13 or 3.14. ChromaDB does not install properly on 3.15 yet.

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env           # Windows: copy .env.example .env
```

Get a free key from https://console.groq.com/keys and put it in `.env`.
Git ignores `.env`, so the key is not uploaded.

The first PDF you process downloads the embedding model (about 90 MB).

## Run

```bash
python test_llm.py        # does the AI reply?
streamlit run app.py      # open the app
python search_pdf.py notes.pdf "your question"   # test the search on its own
python -m pytest tests    # run the tests
```

## Files

| File | Purpose |
| --- | --- |
| `app.py` | Streamlit interface |
| `chunker.py` | Splits pages into chunks with page numbers |
| `vector_store.py` | Embeddings, ChromaDB storage and search |
| `search_pdf.py` | Command-line test of the search |
| `quiz.py` | Quiz marking and weak topic calculation |
| `sample_data.py` | Placeholder content for the interface |
| `pdf_extractor.py` | PDF text extraction with page numbers |
| `test_llm.py` | Groq API key check |
| `tests/` | Automated tests |
| `docs/planning-report.md` | Plan and architecture diagram |
