"""Try the backend without the app: store a PDF, then search it.

Run: python search_pdf.py notes.pdf "your question"
"""

import sys
from pathlib import Path

from chunker import chunk_pages
from pdf_extractor import extract_pages
from vector_store import make_document_id, search_chunks, store_chunks


def main():
    if len(sys.argv) != 3:
        sys.exit('Usage: python search_pdf.py notes.pdf "your question"')

    pdf_path, question = Path(sys.argv[1]), sys.argv[2]
    try:
        pdf_bytes = pdf_path.read_bytes()
        pages = extract_pages(pdf_bytes, pdf_path.name)
    except (OSError, ValueError) as error:
        sys.exit(str(error))

    chunks = chunk_pages(pages)
    document_id = make_document_id(pdf_bytes)
    store_chunks(chunks, document_id)
    print(f"Stored {len(chunks)} chunks from {len(pages)} pages of {pdf_path.name}")

    for rank, match in enumerate(search_chunks(question, document_id), start=1):
        print(f"\n{rank}. Page {match['page_number']} (distance {match['distance']:.2f})")
        print(match["text"][:300])


if __name__ == "__main__":
    main()
