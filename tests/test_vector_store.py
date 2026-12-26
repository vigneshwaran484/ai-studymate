import vector_store
from vector_store import open_collection, search_chunks, store_chunks


def make_chunk(text, page_number, file_name="notes.pdf"):
    return {"text": text, "file_name": file_name, "page_number": page_number}


def test_search_returns_the_closest_chunk_with_its_page():
    store_chunks([make_chunk("cells", 1), make_chunk("atoms", 7)], "doc-a")

    best = search_chunks("atoms", "doc-a")[0]

    assert (best["text"], best["file_name"], best["page_number"]) == (
        "atoms",
        "notes.pdf",
        7,
    )


def test_search_stays_inside_one_document():
    store_chunks([make_chunk("cells", 1)], "doc-a")
    store_chunks([make_chunk("atoms", 2, "other.pdf")], "doc-b")

    assert [match["text"] for match in search_chunks("atoms", "doc-a")] == ["cells"]


def test_storing_again_replaces_the_old_chunks():
    store_chunks([make_chunk("cells", 1), make_chunk("atoms", 2)], "doc-a")
    store_chunks([make_chunk("waves", 1)], "doc-a")

    assert open_collection().get()["documents"] == ["waves"]


def test_document_without_text_can_be_stored_and_searched():
    store_chunks([], "doc-a")

    assert search_chunks("cells", "doc-a") == []


def test_large_documents_are_saved_in_batches(monkeypatch):
    monkeypatch.setattr(vector_store, "BATCH_SIZE", 2)

    store_chunks([make_chunk("cells", number) for number in range(1, 6)], "doc-a")

    pages = [item["page_number"] for item in open_collection().get()["metadatas"]]
    assert sorted(pages) == [1, 2, 3, 4, 5]
