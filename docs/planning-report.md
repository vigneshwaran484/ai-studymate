# AI StudyMate: planning report

## 1. Problem and scope

Students revise from long PDFs and lose time searching for the right page. A
general chatbot can answer from outside the syllabus without showing a source.

AI StudyMate will answer only from the uploaded PDFs, show the file name and page
number, and say so when the material does not contain the answer.

**Target users:** students revising from their own notes and textbooks.

**Planned features:** document Q&A with citations, simple explanations, topic
summaries, quizzes, flashcards, and tracking of weak topics.

## 2. Tools and technologies

| Part | Choice | Reason |
| --- | --- | --- |
| Interface | Streamlit | File upload and UI in plain Python |
| PDF extraction | PyMuPDF | Reads text one page at a time, so page numbers are kept |
| LLM | Groq API, `openai/gpt-oss-20b` | Free tier; the model can be changed in `.env` |
| Embeddings | Sentence Transformers, `all-MiniLM-L6-v2` | Small and runs locally |
| Vector storage | ChromaDB | Stores file name and page number beside each vector |
| Progress storage | SQLite | Included with Python and needs no server |

## 3. Architecture

```mermaid
flowchart TD
    UI[Streamlit interface] -->|PDF file| EX[PDF extraction: PyMuPDF]
    EX -->|text + page number| CH[Chunking]
    CH -->|chunks + metadata| EM[Embeddings: MiniLM]
    EM -->|vectors + metadata| VS[(ChromaDB)]
    UI -->|question or topic| RE[Retrieval]
    VS -->|closest chunks + page numbers| RE
    RE -->|question + chunks| LLM[LLM: Groq]
    LLM -->|grounded text| LF["Learning features: Q&A, summaries, quizzes, flashcards"]
    LF -->|answers + citations| UI
    LF -->|quiz scores by topic| DB[(SQLite)]
    DB -->|weak topics| UI
```

The interface, PDF extraction, chunking, embeddings and ChromaDB storage are built.
The interface shows placeholder answers, summaries and quizzes until retrieval and
the LLM are connected to it.

### Implementation steps

1. Extract text page by page.
2. Split each page into overlapping chunks. A chunk never crosses a page, so its
   citation stays exact.
3. Embed the chunks and store them with file name and page number.
4. Embed the question the same way and retrieve the closest chunks.
5. Ask the LLM to answer only from those chunks and cite them.
6. Build summaries, quizzes and flashcards on the same retrieval step.
7. Save quiz results by topic and show the weak ones.

## 4. Data and testing

Sample material: text PDFs of course notes, a PDF with a blank page, and a scanned PDF.

| Check | Method |
| --- | --- |
| Page numbers | Automated tests on PDFs with known text (done) |
| Answer accuracy | Compare with a hand-written question and answer list |
| Citations | Open the cited page and confirm it supports the answer |
| Quiz quality | Review questions by hand against the source |
| Unsupported questions | Ask about topics not in the PDF and expect a refusal |

## 5. Team and timeline

Individual project by Vigneshwaran C.

| Week | Target |
| --- | --- |
| 1 | Setup, API check, PDF upload and text extraction |
| 2 | Chunking, embeddings, ChromaDB and retrieval |
| 3 | Q&A with citations, summaries, quizzes and flashcards |
| 4 | Progress tracking, testing, deployment, report and demo video |

**Expected challenges:** scanned PDFs need OCR, tables can extract in the wrong
order, and the free API tier has rate limits.

**Dependencies:** Q&A, quizzes and flashcards all depend on retrieval working well.
