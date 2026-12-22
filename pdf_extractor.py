"""Extract text from a PDF, keeping the page number of every piece of text."""

import pymupdf


def extract_pages(pdf_bytes, file_name):
    """Return one dictionary per page: file name, page number and text.

    Raises ValueError if the file cannot be read as a PDF.
    """
    try:
        document = pymupdf.open(stream=pdf_bytes, filetype="pdf")
    except (pymupdf.FileDataError, pymupdf.EmptyFileError) as error:
        raise ValueError(f"{file_name} is not a readable PDF.") from error

    with document:
        if document.needs_pass:
            raise ValueError(f"{file_name} is password protected.")

        pages = []
        # PyMuPDF counts pages from 0, but people count from 1.
        for page_number, page in enumerate(document, start=1):
            pages.append(
                {
                    "file_name": file_name,
                    "page_number": page_number,
                    "text": page.get_text().strip(),
                }
            )
        return pages
