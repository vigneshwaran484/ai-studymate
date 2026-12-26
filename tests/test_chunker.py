import pytest

from chunker import chunk_pages


def make_page(number, word_count):
    words = [f"p{number}w{index}" for index in range(word_count)]
    return {"file_name": "notes.pdf", "page_number": number, "text": " ".join(words)}


def test_chunks_overlap_and_cover_the_whole_page():
    chunks = chunk_pages([make_page(1, 10)], chunk_words=4, overlap_words=1)

    assert [chunk["text"] for chunk in chunks] == [
        "p1w0 p1w1 p1w2 p1w3",
        "p1w3 p1w4 p1w5 p1w6",
        "p1w6 p1w7 p1w8 p1w9",
    ]


def test_each_chunk_keeps_its_own_page_number():
    pages = [make_page(1, 6), make_page(2, 0), make_page(3, 6)]

    chunks = chunk_pages(pages, chunk_words=4, overlap_words=1)

    assert [chunk["page_number"] for chunk in chunks] == [1, 1, 3, 3]
    for chunk in chunks:
        prefix = f"p{chunk['page_number']}w"
        assert all(word.startswith(prefix) for word in chunk["text"].split())


def test_overlap_must_be_smaller_than_the_chunk():
    with pytest.raises(ValueError):
        chunk_pages([make_page(1, 5)], chunk_words=4, overlap_words=4)
