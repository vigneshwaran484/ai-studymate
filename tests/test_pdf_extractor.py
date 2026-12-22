import pymupdf
import pytest

from pdf_extractor import extract_pages


def make_pdf(page_texts, **save_options):
    """Build a small PDF in memory with one page per string."""
    with pymupdf.open() as document:
        for text in page_texts:
            page = document.new_page()
            if text:
                page.insert_text((72, 72), text)
        return document.tobytes(**save_options)


def test_text_is_matched_to_the_right_page_number():
    pages = extract_pages(make_pdf(["Cells", "Atoms"]), "notes.pdf")

    assert pages == [
        {"file_name": "notes.pdf", "page_number": 1, "text": "Cells"},
        {"file_name": "notes.pdf", "page_number": 2, "text": "Atoms"},
    ]


def test_blank_page_is_kept_so_numbering_stays_correct():
    pages = extract_pages(make_pdf(["Cells", "", "Atoms"]), "notes.pdf")

    assert pages[1]["text"] == ""
    assert pages[2]["page_number"] == 3


@pytest.mark.parametrize("bad_bytes", [b"", b"this is not a pdf"])
def test_unreadable_file_gives_clear_error(bad_bytes):
    with pytest.raises(ValueError, match="not a readable PDF"):
        extract_pages(bad_bytes, "bad.pdf")


def test_password_protected_pdf_gives_clear_error():
    locked = make_pdf(
        ["Secret"],
        encryption=pymupdf.PDF_ENCRYPT_AES_256,
        user_pw="student",
        owner_pw="owner",
    )
    with pytest.raises(ValueError, match="password protected"):
        extract_pages(locked, "locked.pdf")
