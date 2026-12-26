"""Use the app the way a student would, without opening a browser."""

from pathlib import Path

import pymupdf
import pytest
from streamlit.testing.v1 import AppTest

from sample_data import SAMPLE_QUIZ
from vector_store import search_chunks

APP_FILE = str(Path(__file__).parent.parent / "app.py")


def button(app, label):
    return next(item for item in app.button if item.label == label)


def metrics(app):
    return {item.label: item.value for item in app.metric}


@pytest.fixture
def app():
    return AppTest.from_file(APP_FILE).run()


@pytest.fixture
def ready_app(app):
    with pymupdf.open() as document:
        document.new_page().insert_text((72, 72), "Cells")
        pdf_bytes = document.tobytes()
    app.file_uploader[0].upload("notes.pdf", pdf_bytes, "application/pdf").run()
    button(app, "Process document").click().run()
    assert not app.exception
    return app


def test_features_are_locked_until_a_pdf_is_processed(app):
    assert not app.exception
    assert app.chat_input[0].disabled
    assert button(app, "Generate summary").disabled
    assert button(app, "Generate quiz").disabled


def test_status_shows_the_file_name(ready_app):
    assert "Ready: notes.pdf" in [item.value for item in ready_app.success]


def test_processing_stores_searchable_chunks(ready_app):
    document_id = ready_app.session_state["document"]["id"]

    matches = search_chunks("cells", document_id)

    assert [(match["text"], match["page_number"]) for match in matches] == [("Cells", 1)]
    assert "1 chunk(s) stored for search" in [item.value for item in ready_app.caption]


def test_unreadable_pdf_shows_an_error(app):
    app.file_uploader[0].upload("bad.pdf", b"not a pdf", "application/pdf").run()
    button(app, "Process document").click().run()

    assert "bad.pdf is not a readable PDF." in [item.value for item in app.error]
    assert app.chat_input[0].disabled


def test_chat_reply_shows_a_source_page(ready_app):
    ready_app.chat_input[0].set_value("What is a chloroplast?").run()

    assert [message.name for message in ready_app.chat_message] == ["user", "assistant"]
    assert any("Source: page 2" in item.value for item in ready_app.markdown)


def test_summary_is_shown(ready_app):
    button(ready_app, "Generate summary").click().run()

    assert any("Key points" in item.value for item in ready_app.markdown)


def test_quiz_needs_every_answer(ready_app):
    button(ready_app, "Generate quiz").click().run()
    button(ready_app, "Submit answers").click().run()

    assert "Your score" not in metrics(ready_app)
    assert "Answer every question before submitting." in [
        item.value for item in ready_app.warning
    ]


def test_quiz_score_is_shown_and_added_to_progress(ready_app):
    button(ready_app, "Generate quiz").click().run()
    for radio, question in zip(ready_app.radio, SAMPLE_QUIZ, strict=True):
        radio.set_value(question["answer"])
    button(ready_app, "Submit answers").click().run()

    assert not ready_app.exception
    assert metrics(ready_app)["Your score"] == "3 / 3"
    assert metrics(ready_app)["Overall quiz score"] == "70%"  # 20/30 becomes 23/33
    assert button(ready_app, "Submit answers").disabled


def test_removing_the_pdf_locks_the_features_again(ready_app):
    ready_app.file_uploader[0].clear().run()

    assert not ready_app.exception
    assert ready_app.chat_input[0].disabled


def test_starter_pill_sends_question_and_clear_chat_resets(ready_app):
    pill_label = ":material/lightbulb: Where does photosynthesis happen?"
    ready_app.pills[0].set_value(pill_label).run()

    assert not ready_app.exception
    assert [message.name for message in ready_app.chat_message] == ["user", "assistant"]
    button(ready_app, "Clear chat").click().run()

    assert not ready_app.exception
    assert list(ready_app.chat_message) == []


def test_retake_quiz_unlocks_submit_button(ready_app):
    button(ready_app, "Generate quiz").click().run()
    for radio, question in zip(ready_app.radio, SAMPLE_QUIZ, strict=True):
        radio.set_value(question["answer"])
    button(ready_app, "Submit answers").click().run()

    assert button(ready_app, "Submit answers").disabled
    button(ready_app, "Retake quiz").click().run()

    assert not ready_app.exception
    assert not button(ready_app, "Submit answers").disabled
    assert "Your score" not in metrics(ready_app)


def test_reset_progress_restores_sample_scores(ready_app):
    button(ready_app, "Generate quiz").click().run()
    for radio, question in zip(ready_app.radio, SAMPLE_QUIZ, strict=True):
        radio.set_value(question["answer"])
    button(ready_app, "Submit answers").click().run()
    assert metrics(ready_app)["Overall quiz score"] == "70%"

    button(ready_app, "Reset to sample scores").click().run()
    assert not ready_app.exception
    assert metrics(ready_app)["Overall quiz score"] == "67%"


def test_switching_to_shorter_pdf_resets_preview_page(app):
    with pymupdf.open() as document:
        document.new_page().insert_text((72, 72), "Page one")
        document.new_page().insert_text((72, 72), "Page two")
        two_page_pdf = document.tobytes()
    with pymupdf.open() as document:
        document.new_page().insert_text((72, 72), "Single page")
        one_page_pdf = document.tobytes()

    app.file_uploader[0].upload("long.pdf", two_page_pdf, "application/pdf").run()
    button(app, "Process document").click().run()
    app.session_state["extracted_text_expander"] = True
    app.run()
    app.number_input[0].set_value(2).run()
    assert any("Page two" in item.value for item in app.text)

    app.file_uploader[0].upload("short.pdf", one_page_pdf, "application/pdf").run()
    button(app, "Process document").click().run()
    assert not app.exception
    app.session_state["extracted_text_expander"] = True
    app.run()
    assert not app.exception
    assert any("Single page" in item.value for item in app.text)
