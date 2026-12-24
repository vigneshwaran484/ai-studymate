"""AI StudyMate user interface.

PDF upload and text extraction are real. Answers, summaries, quiz questions and
starting progress are placeholders from sample_data.py until the backend is ready.
"""

import streamlit as st

from pdf_extractor import extract_pages
from quiz import add_results, mark_quiz, topic_percentages, weak_topics
from sample_data import SAMPLE_ANSWER, SAMPLE_PROGRESS, SAMPLE_QUIZ, SAMPLE_SUMMARY


def reset_document():
    """Forget the document and everything made from it."""
    st.session_state.document = None
    st.session_state.messages = []
    st.session_state.summary = None
    st.session_state.quiz = None
    st.session_state.quiz_results = None


def start_session():
    """Streamlit reruns this file on every click, so data is kept in session_state."""
    if "document" not in st.session_state:
        reset_document()
        st.session_state.quiz_number = 0
        st.session_state.progress = SAMPLE_PROGRESS


def show_sidebar():
    with st.sidebar:
        st.header("Study material")
        # Choosing or removing a file runs reset_document, so old answers never
        # stay on screen beside a new PDF.
        uploaded_file = st.file_uploader(
            "Choose a PDF", type="pdf", on_change=reset_document
        )

        if st.button(
            "Process document",
            type="primary",
            width="stretch",
            disabled=uploaded_file is None,
        ):
            reset_document()
            try:
                with st.spinner("Reading the PDF..."):
                    pages = extract_pages(uploaded_file.getvalue(), uploaded_file.name)
                st.session_state.document = {"name": uploaded_file.name, "pages": pages}
            except ValueError as error:
                st.error(str(error))

        show_status(uploaded_file)


def show_status(uploaded_file):
    st.subheader("Status")
    document = st.session_state.document

    if uploaded_file is None:
        st.info("No file uploaded")
        return
    if document is None:
        st.warning(f"Not processed: {uploaded_file.name}")
        return

    pages = document["pages"]
    st.success(f"Ready: {document['name']}")
    st.caption(f"{len(pages)} page(s) read")

    empty_pages = [str(page["page_number"]) for page in pages if not page["text"]]
    if empty_pages:
        st.warning(f"No text on page(s) {', '.join(empty_pages)}. They may be scanned.")

    with st.expander("View extracted text"):
        page_number = st.number_input("Page", min_value=1, max_value=len(pages))
        st.text(pages[page_number - 1]["text"] or "(no text on this page)")


def show_message(message):
    with st.chat_message(message["role"]):
        st.write(message["text"])
        if message["role"] == "assistant":
            with st.container(border=True):
                st.markdown(f"**Source: page {message['page_number']}** (sample)")
                st.caption(message["passage"])


def show_chat_tab(ready):
    st.subheader("Ask your notes")
    st.caption("Answers will come only from the uploaded PDF. Replies are samples for now.")

    # The container keeps the conversation above the input box.
    conversation = st.container()
    question = st.chat_input("Ask a question about your PDF", disabled=not ready)

    if question:
        st.session_state.messages.append({"role": "user", "text": question})
        st.session_state.messages.append({"role": "assistant", **SAMPLE_ANSWER})

    with conversation:
        for message in st.session_state.messages:
            show_message(message)


def show_summary_tab(ready):
    st.subheader("Summary")
    st.caption("Sample content for now.")

    if st.button("Generate summary", disabled=not ready):
        st.session_state.summary = SAMPLE_SUMMARY

    summary = st.session_state.summary
    if summary:
        with st.container(border=True):
            st.write(summary["overview"])
            st.markdown("**Key points**")
            for point in summary["key_points"]:
                st.markdown(f"- {point}")


def show_quiz_tab(ready):
    st.subheader("Quiz")
    st.caption("Sample questions for now.")

    if st.button("Generate quiz", disabled=not ready):
        st.session_state.quiz = SAMPLE_QUIZ
        st.session_state.quiz_results = None
        st.session_state.quiz_number += 1  # new widget keys, so old choices clear

    questions = st.session_state.quiz
    if not questions:
        return

    already_marked = st.session_state.quiz_results is not None
    answers = []

    # A form sends all the answers together when the button is pressed.
    with st.form("quiz_form"):
        for index, question in enumerate(questions):
            answers.append(
                st.radio(
                    f"{index + 1}. {question['question']}",
                    question["options"],
                    index=None,
                    key=f"quiz_{st.session_state.quiz_number}_{index}",
                )
            )
        submitted = st.form_submit_button("Submit answers", disabled=already_marked)

    if submitted:
        if None in answers:
            st.warning("Answer every question before submitting.")
            return
        results = mark_quiz(questions, answers)
        st.session_state.quiz_results = results
        st.session_state.progress = add_results(st.session_state.progress, results)
        st.rerun()  # redraw with the submit button locked and the score shown

    if already_marked:
        show_quiz_score(questions, st.session_state.quiz_results)


def show_quiz_score(questions, results):
    score = sum(result["correct"] for result in results)
    st.metric("Your score", f"{score} / {len(results)}")

    for index, (question, result) in enumerate(zip(questions, results), start=1):
        feedback = f"{index}. {question['explanation']} (page {question['page_number']})"
        if result["correct"]:
            st.success(f"Correct. {feedback}")
        else:
            st.error(f"Answer: {question['answer']}. {feedback}")


def show_progress_tab():
    st.subheader("Progress")
    st.caption("Starts with sample scores. Quizzes you submit are added until you reload.")

    progress = st.session_state.progress
    percentages = topic_percentages(progress)
    weak = weak_topics(percentages)
    correct = sum(marks["correct"] for marks in progress.values())
    total = sum(marks["total"] for marks in progress.values())

    topics_column, score_column, weak_column = st.columns(3)
    topics_column.metric("Topics covered", len(progress))
    score_column.metric("Overall quiz score", f"{round(100 * correct / total)}%")
    weak_column.metric("Weak areas", len(weak))

    st.markdown("**Quiz scores by topic**")
    for topic, marks in progress.items():
        label = f"{topic}: {marks['correct']} / {marks['total']} ({percentages[topic]}%)"
        st.progress(percentages[topic], text=label)

    st.markdown("**Weak areas**")
    if weak:
        for topic in weak:
            st.warning(f"Revise {topic} ({percentages[topic]}%)")
    else:
        st.success("No weak areas right now.")


def main():
    st.set_page_config(page_title="AI StudyMate", page_icon="📘", layout="wide")
    start_session()

    show_sidebar()
    ready = st.session_state.document is not None

    st.title("AI StudyMate")
    if not ready:
        st.info("Upload a PDF in the sidebar and press Process document to begin.")

    # Quiz is drawn before Progress, so a new score is already counted there.
    chat_tab, summary_tab, quiz_tab, progress_tab = st.tabs(
        ["Chat Q&A", "Summary", "Quiz", "Progress"]
    )
    with chat_tab:
        show_chat_tab(ready)
    with summary_tab:
        show_summary_tab(ready)
    with quiz_tab:
        show_quiz_tab(ready)
    with progress_tab:
        show_progress_tab()


main()
