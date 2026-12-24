"""Use the app the way a student would, without opening a browser."""

from pathlib import Path

import pymupdf
import pytest
from streamlit.testing.v1 import AppTest

from sample_data import SAMPLE_QUIZ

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
