"""AI StudyMate, week 1: upload a PDF and see its text page by page."""

import streamlit as st

from pdf_extractor import extract_pages

st.set_page_config(page_title="AI StudyMate", page_icon="📘")
st.title("AI StudyMate")
st.write("Upload a study PDF to extract its text with page numbers.")

uploaded_file = st.file_uploader("Choose a PDF", type="pdf")

if uploaded_file is None:
    st.info("No PDF uploaded yet.")
    st.stop()

try:
    pages = extract_pages(uploaded_file.getvalue(), uploaded_file.name)
except ValueError as error:
    st.error(str(error))
    st.stop()

empty_pages = [page["page_number"] for page in pages if not page["text"]]

st.success(f"Read {len(pages)} page(s) from {uploaded_file.name}")

if empty_pages:
    page_list = ", ".join(str(number) for number in empty_pages)
    st.warning(f"No text found on page(s) {page_list}. They may be scanned images.")

for page in pages:
    with st.expander(f"Page {page['page_number']}"):
        st.text(page["text"] or "(no text on this page)")
