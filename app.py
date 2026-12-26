"""AI StudyMate user interface.

PDF extraction, chunking and vector storage are real. Answers, summaries, quiz
questions and starting progress are placeholders from sample_data.py for now.
"""

import uuid

import pandas as pd
import streamlit as st

from chunker import chunk_pages
from pdf_extractor import extract_pages
from quiz import (
    WEAK_BELOW_PERCENT,
    add_results,
    mark_quiz,
    topic_percentages,
    weak_topics,
)
from sample_data import SAMPLE_ANSWER, SAMPLE_PROGRESS, SAMPLE_QUIZ, SAMPLE_SUMMARY
from vector_store import make_document_id, store_chunks

STARTER_QUESTIONS = {
    ":material/lightbulb: Where does photosynthesis happen?": (
        "Where does photosynthesis take place in a plant cell?"
    ),
    ":material/edit_note: Summarize the key terms": (
        "What are the main terms covered in these notes?"
    ),
    ":material/school: Compare chloroplasts and mitochondria": (
        "How do chloroplasts and mitochondria differ?"
    ),
}


def reset_document():
    """Forget the document and everything made from it."""
    st.session_state.document = None
    st.session_state.messages = []
    st.session_state.summary = None
    st.session_state.quiz = None
    st.session_state.quiz_results = None
    st.session_state.pop("preview_page", None)
    st.session_state.pop("starter_question_pills", None)


def clear_chat():
    """Clear only the current chat thread."""
    st.session_state.messages = []
    st.session_state.pop("starter_question_pills", None)


def reset_quiz():
    """Clear submitted quiz answers so the student can try again."""
    st.session_state.quiz_results = None
    st.session_state.quiz_number += 1


def reset_progress():
    """Restore the starting sample progress."""
    st.session_state.progress = SAMPLE_PROGRESS


def start_session():
    """Streamlit reruns this file on every click, so data is kept in session_state."""
    if "document" not in st.session_state:
        reset_document()
        st.session_state.quiz_number = 0
        st.session_state.progress = SAMPLE_PROGRESS


def process_document(uploaded_file):
    """Read the PDF, split it into chunks and save them in the vector database."""
    pdf_bytes = uploaded_file.getvalue()
    pages = extract_pages(pdf_bytes, uploaded_file.name)
    chunks = chunk_pages(pages)
    document_id = make_document_id(pdf_bytes)
    store_chunks(chunks, document_id)
    return {
        "id": document_id,
        "name": uploaded_file.name,
        "pages": pages,
        "chunk_count": len(chunks),
    }


def format_summary_markdown(summary, document_name):
    """Build a downloadable Markdown summary."""
    lines = [f"# Summary: {document_name}", "", summary["overview"], "", "## Key points"]
    lines.extend(f"- {point}" for point in summary["key_points"])
    return "\n".join(lines) + "\n"


def show_header(ready):
    """Render the page title and compact document status badge."""
    with st.container(
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    ):
        with st.container(gap="xsmall"):
            st.title("AI StudyMate", icon=":material/menu_book:")
            st.caption(
                "Study from your PDFs with page-cited answers, summaries, quizzes, and topic tracking."
            )
        if ready:
            document = st.session_state.document
            page_count = len(document["pages"])
            page_label = "page" if page_count == 1 else "pages"
            st.badge(
                f"{document['name']} · {page_count} {page_label}",
                icon=":material/check_circle:",
                color="green",
            )
        else:
            st.badge(
                "Waiting for PDF",
                icon=":material/upload_file:",
                color="gray",
            )


def show_onboarding():
    """Guide students through the three-step workflow before a PDF is processed."""
    st.info(
        "Upload a PDF in the sidebar and press Process document to begin.",
        icon=":material/upload_file:",
    )
    steps = [
        (
            "1. Upload a PDF",
            ":material/upload_file:",
            "Choose lecture notes, slides, or a textbook chapter from the sidebar.",
        ),
        (
            "2. Extract pages",
            ":material/document_scanner:",
            "PyMuPDF reads text page by page so every citation keeps its exact page number.",
        ),
        (
            "3. Study actively",
            ":material/quiz:",
            "Ask questions, review key takeaways, take quizzes, and spot weak topics.",
        ),
    ]
    with st.grid(3, gap="small"):
        for title, icon, description in steps:
            with st.card(title, icon=icon):
                st.caption(description)


def show_sidebar():
    with st.sidebar:
        st.header("Study material", icon=":material/folder_open:")
        # Choosing or removing a file runs reset_document, so old answers never
        # stay on screen beside a new PDF.
        uploaded_file = st.file_uploader(
            "Choose a PDF",
            type="pdf",
            on_change=reset_document,
            help="Text-based PDFs extract cleanly. Scanned pages without embedded text will be flagged.",
        )

        if st.button(
            "Process document",
            type="primary",
            icon=":material/play_arrow:",
            width="stretch",
            disabled=uploaded_file is None,
        ):
            reset_document()
            try:
                with st.spinner("Reading and indexing the PDF..."):
                    st.session_state.document = process_document(uploaded_file)
            except ValueError as error:
                st.error(str(error), icon=":material/error:")
            except OSError:
                st.error(
                    "Could not load the embedding model. The first run needs internet.",
                    icon=":material/error:",
                )

        show_status(uploaded_file)

        st.space("small")
        st.caption(
            ":material/info: PDF extraction and indexing are live. AI replies, summaries, quizzes, and starting scores use sample data for now."
        )


def show_status(uploaded_file):
    st.subheader("Status", icon=":material/fact_check:")
    document = st.session_state.document

    if uploaded_file is None:
        st.info("No file uploaded", icon=":material/upload_file:")
        return
    if document is None:
        st.warning(
            f"Not processed: {uploaded_file.name}",
            icon=":material/warning:",
        )
        return

    pages = document["pages"]
    empty_pages = [str(page["page_number"]) for page in pages if not page["text"]]
    word_count = sum(len(page["text"].split()) for page in pages)

    st.success(f"Ready: {document['name']}", icon=":material/check_circle:")

    pages_col, words_col = st.columns(2)
    pages_col.metric("Pages", len(pages), border=True, height="stretch")
    words_col.metric("Words", f"{word_count:,}", border=True, height="stretch")

    st.caption(f"{document['chunk_count']:,} chunk(s) stored for search")

    if empty_pages:
        st.warning(
            f"No text found on page(s) {', '.join(empty_pages)}. They may be scanned images.",
            title="Blank or scanned pages",
            icon=":material/warning:",
        )

    with st.expander(
        "View extracted text",
        icon=":material/description:",
        on_change="rerun",
        key="extracted_text_expander",
    ) as preview:
        if preview.open:
            page_number = st.number_input(
                "Page",
                min_value=1,
                max_value=len(pages),
                value=1,
                key="preview_page",
            )
            page_text = pages[page_number - 1]["text"]
            page_words = len(page_text.split())
            st.caption(f"{page_words:,} words on page {page_number}")
            with st.container(height=260, border=True):
                st.text(page_text or "(no text on this page)")


def show_message(message):
    avatar = (
        ":material/person:"
        if message["role"] == "user"
        else ":material/auto_stories:"
    )
    with st.chat_message(message["role"], avatar=avatar):
        st.write(message["text"])
        if message["role"] == "assistant":
            with st.container(border=True):
                st.markdown(
                    f":material/bookmark: **Source: page {message['page_number']}** (sample)"
                )
                st.caption(f':material/format_quote: "{message["passage"]}"')
            st.feedback(
                "thumbs",
                key=f"feedback_{message['id']}",
                persist_state="session",
            )


def show_chat_tab(ready):
    with st.container(
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    ):
        with st.container(gap="xsmall"):
            st.subheader("Ask your notes", icon=":material/chat:")
            st.caption(
                "Answers will come only from the uploaded PDF. :orange-badge[Sample replies]"
            )
        if st.session_state.messages:
            st.button(
                "Clear chat",
                icon=":material/delete_sweep:",
                type="tertiary",
                on_click=clear_chat,
            )

    # The container keeps the conversation above the input box.
    conversation = st.container()
    empty_slot = conversation.empty()
    question = st.chat_input("Ask a question about your PDF", disabled=not ready)

    if not st.session_state.messages:
        with empty_slot.container(border=True):
            if ready:
                st.markdown("**Ready to explore your notes**")
                st.caption(
                    "Pick a suggested question below or type your own to see a cited sample answer."
                )
                selected = st.pills(
                    "Suggested questions",
                    list(STARTER_QUESTIONS),
                    label_visibility="collapsed",
                    key="starter_question_pills",
                )
                if selected:
                    question = STARTER_QUESTIONS[selected]
            else:
                st.markdown("**Chat unlocks once a PDF is processed**")
                st.caption(
                    "You will be able to ask questions and jump straight to the cited page number."
                )

    if question:
        empty_slot.empty()
        st.session_state.messages.append(
            {"id": uuid.uuid4().hex, "role": "user", "text": question}
        )
        st.session_state.messages.append(
            {"id": uuid.uuid4().hex, "role": "assistant", **SAMPLE_ANSWER}
        )
        st.session_state.pop("starter_question_pills", None)
        st.rerun()

    with conversation:
        for message in st.session_state.messages:
            show_message(message)


def show_summary_tab(ready):
    summary = st.session_state.summary

    with st.container(
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    ):
        with st.container(gap="xsmall"):
            st.subheader("Summary", icon=":material/summarize:")
            st.caption(
                "A quick overview and bulleted takeaways from your notes. :orange-badge[Sample content]"
            )
        generate_clicked = st.button(
            "Generate summary",
            icon=":material/auto_awesome:",
            type="primary" if (ready and not summary) else "secondary",
            disabled=not ready,
        )

    if generate_clicked:
        st.session_state.summary = SAMPLE_SUMMARY
        summary = SAMPLE_SUMMARY

    if not summary:
        with st.container(border=True):
            if ready:
                st.markdown("**No summary generated yet**")
                st.caption(
                    "Press Generate summary to build an overview and list of key points."
                )
            else:
                st.markdown("**Summary unlocks once a PDF is processed**")
                st.caption(
                    "Upload and process a PDF in the sidebar to generate revision notes."
                )
        return

    overview_col, points_col = st.columns([2, 3])
    with overview_col:
        with st.container(border=True, height="stretch"):
            st.markdown(":material/article: **Overview**")
            st.write(summary["overview"])
            st.space("stretch")
            document_name = (
                st.session_state.document["name"]
                if st.session_state.document
                else "notes.pdf"
            )
            st.download_button(
                "Download summary",
                data=format_summary_markdown(summary, document_name),
                file_name=f"{document_name.removesuffix('.pdf')}-summary.md",
                mime="text/markdown",
                icon=":material/download:",
                width="stretch",
            )
    with points_col:
        with st.container(border=True, height="stretch"):
            st.markdown(":material/checklist: **Key points**")
            for point in summary["key_points"]:
                st.markdown(f"- {point}")


def show_quiz_tab(ready):
    questions = st.session_state.quiz

    with st.container(
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    ):
        with st.container(gap="xsmall"):
            st.subheader("Quiz", icon=":material/quiz:")
            st.caption(
                "Test your recall and add results straight to your progress dashboard. :orange-badge[Sample questions]"
            )
        generate_clicked = st.button(
            "Generate quiz",
            icon=":material/auto_awesome:",
            type="primary" if (ready and not questions) else "secondary",
            disabled=not ready,
        )

    if generate_clicked:
        st.session_state.quiz = SAMPLE_QUIZ
        st.session_state.quiz_results = None
        st.session_state.quiz_number += 1  # new widget keys, so old choices clear
        questions = SAMPLE_QUIZ

    if not questions:
        with st.container(border=True):
            if ready:
                st.markdown("**No quiz generated yet**")
                st.caption(
                    "Press Generate quiz to practice with multiple-choice questions."
                )
            else:
                st.markdown("**Quiz unlocks once a PDF is processed**")
                st.caption(
                    "Upload and process a PDF in the sidebar to generate practice questions."
                )
        return

    already_marked = st.session_state.quiz_results is not None
    answers = []

    if already_marked:
        show_quiz_score(questions, st.session_state.quiz_results)

    # A form sends all the answers together when the button is pressed.
    with st.form("quiz_form", border=False):
        for index, question in enumerate(questions):
            with st.container(border=True):
                with st.container(
                    horizontal=True,
                    vertical_alignment="center",
                    horizontal_alignment="distribute",
                ):
                    st.caption(f"Question {index + 1} of {len(questions)}")
                    st.badge(question["topic"], color="primary")
                answers.append(
                    st.radio(
                        f"{index + 1}. {question['question']}",
                        question["options"],
                        index=None,
                        key=f"quiz_{st.session_state.quiz_number}_{index}",
                    )
                )

        with st.container(horizontal=True, vertical_alignment="center"):
            submitted = st.form_submit_button(
                "Submit answers",
                type="primary",
                icon=":material/task_alt:",
                disabled=already_marked,
            )
            if not already_marked:
                st.caption("Answer every question before submitting.")

    if submitted:
        if None in answers:
            st.warning(
                "Answer every question before submitting.",
                icon=":material/warning:",
            )
            return
        results = mark_quiz(questions, answers)
        st.session_state.quiz_results = results
        st.session_state.progress = add_results(st.session_state.progress, results)
        st.rerun()  # redraw with the submit button locked and the score shown


def show_quiz_score(questions, results):
    score = sum(result["correct"] for result in results)
    total = len(results)
    accuracy = round(100 * score / total)
    status_label = "On track" if accuracy >= WEAK_BELOW_PERCENT else "Revise notes"

    score_col, accuracy_col, status_col = st.columns(3)
    score_col.metric("Your score", f"{score} / {total}", border=True, height="stretch")
    accuracy_col.metric("Accuracy", f"{accuracy}%", border=True, height="stretch")
    status_col.metric("Status", status_label, border=True, height="stretch")

    with st.container(
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    ):
        st.markdown("**Answer review**")
        st.button(
            "Retake quiz",
            icon=":material/replay:",
            type="secondary",
            on_click=reset_quiz,
        )

    for index, (question, result) in enumerate(zip(questions, results), start=1):
        feedback = f"{question['explanation']} (page {question['page_number']})"
        if result["correct"]:
            st.success(
                feedback,
                title=f"Question {index}: Correct",
                icon=":material/check_circle:",
            )
        else:
            st.error(
                f"Answer: {question['answer']}. {feedback}",
                title=f"Question {index}: Incorrect",
                icon=":material/cancel:",
            )


def show_progress_chart(percentages, weak):
    """Render a theme-aware ECharts bar chart with the revision target line."""
    rows = [
        {"topic": topic, "score": score / 100}
        for topic, score in sorted(percentages.items(), key=lambda item: item[1])
    ]
    df = pd.DataFrame(rows)

    if weak:
        weak_list = ", ".join(weak)
        alt_text = (
            f"Quiz accuracy by topic. Below the {WEAK_BELOW_PERCENT}% target: {weak_list}."
        )
    else:
        alt_text = (
            f"Quiz accuracy by topic. Every topic meets or exceeds the {WEAK_BELOW_PERCENT}% target."
        )

    chart_height = max(200, 72 + 44 * len(rows))
    st.echarts_chart(
        {
            "dataset": {"source": df},
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "grid": {"left": 16, "right": 56, "top": 28, "bottom": 16, "containLabel": True},
            "xAxis": {
                "type": "value",
                "min": 0,
                "max": 1,
                "axisLabel": {"formatter": "percent"},
            },
            "yAxis": {"type": "category"},
            "series": [
                {
                    "type": "bar",
                    "name": "Score",
                    "barMaxWidth": 28,
                    "encode": {"x": "score", "y": "topic", "tooltip": ["score"]},
                    "tooltip": {"valueFormatter": "percent"},
                    "label": {
                        "show": True,
                        "position": "right",
                        "formatter": "percent",
                    },
                    "markLine": {
                        "symbol": ["none", "none"],
                        "silent": True,
                        "label": {
                            "formatter": f"{WEAK_BELOW_PERCENT}% target",
                            "position": "insideEndTop",
                        },
                        "data": [{"xAxis": WEAK_BELOW_PERCENT / 100}],
                    },
                }
            ],
        },
        height=chart_height,
        key="topic_progress_chart",
        alt=alt_text,
    )


def show_progress_tab():
    progress = st.session_state.progress
    percentages = topic_percentages(progress)
    weak = weak_topics(percentages)
    correct = sum(marks["correct"] for marks in progress.values())
    total = sum(marks["total"] for marks in progress.values())
    overall_pct = round(100 * correct / total)

    with st.container(
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    ):
        with st.container(gap="xsmall"):
            st.subheader("Progress", icon=":material/trending_up:")
            st.caption(
                "Starts with sample scores. Quizzes you submit are added until you reload."
            )
        if progress != SAMPLE_PROGRESS:
            st.button(
                "Reset to sample scores",
                icon=":material/restart_alt:",
                type="tertiary",
                on_click=reset_progress,
            )

    topics_column, score_column, weak_column = st.columns(3)
    topics_column.metric("Topics covered", len(progress), border=True, height="stretch")
    score_column.metric(
        "Overall quiz score",
        f"{overall_pct}%",
        border=True,
        height="stretch",
    )
    weak_column.metric("Weak areas", len(weak), border=True, height="stretch")

    with st.card(
        "Score by topic",
        icon=":material/bar_chart:",
        caption=f"Dashed line marks the {WEAK_BELOW_PERCENT}% revision target",
    ):
        show_progress_chart(percentages, weak)

    breakdown_col, focus_col = st.columns([3, 2])
    with breakdown_col:
        with st.card("Score breakdown", icon=":material/checklist:"):
            for topic, marks in progress.items():
                pct = percentages[topic]
                badge = (
                    ":orange-badge[Needs revision]"
                    if pct < WEAK_BELOW_PERCENT
                    else ":green-badge[On track]"
                )
                with st.container(
                    horizontal=True,
                    vertical_alignment="center",
                    horizontal_alignment="distribute",
                ):
                    st.markdown(f"**{topic}** {badge}")
                    st.caption(f"{marks['correct']} / {marks['total']} ({pct}%)")
                st.progress(pct)

    with focus_col:
        with st.card("Focus next", icon=":material/priority_high:"):
            if weak:
                for topic in weak:
                    st.warning(
                        f"Revise {topic} ({percentages[topic]}%)",
                        title=topic,
                        icon=":material/warning:",
                    )
            else:
                st.success(
                    "No weak areas right now.",
                    title="All topics on track",
                    icon=":material/check_circle:",
                )
            st.caption(
                f"Topics scoring below {WEAK_BELOW_PERCENT}% are prioritized weakest-first."
            )


def main():
    st.set_page_config(
        page_title="AI StudyMate",
        page_icon=":material/menu_book:",
        layout="wide",
    )
    start_session()

    show_sidebar()
    ready = st.session_state.document is not None

    show_header(ready)
    if not ready:
        show_onboarding()

    # Quiz is drawn before Progress, so a new score is already counted there.
    chat_tab, summary_tab, quiz_tab, progress_tab = st.tabs(
        [
            ":material/chat: Chat Q&A",
            ":material/summarize: Summary",
            ":material/quiz: Quiz",
            ":material/trending_up: Progress",
        ]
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
