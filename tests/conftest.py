import pytest

import vector_store


def fake_embed(texts):
    """A quick stand-in for the model: counts a few known words."""
    known_words = ["cells", "atoms", "waves"]
    return [
        [float(text.lower().count(word)) for word in known_words] + [0.1]
        for text in texts
    ]


@pytest.fixture(autouse=True)
def separate_test_database(tmp_path, monkeypatch):
    """Keep tests fast, and away from the real database in data/."""
    monkeypatch.setattr(vector_store, "DATA_FOLDER", tmp_path / "chroma")
    monkeypatch.setattr(vector_store, "embed_texts", fake_embed)
