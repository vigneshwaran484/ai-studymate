"""Split page text into small overlapping chunks that remember their page."""

# The embedding model reads at most 256 tokens and ignores the rest. A word is often
# more than one token, so 80 words leaves room for technical text.
CHUNK_WORDS = 80
OVERLAP_WORDS = 15


def chunk_pages(pages, chunk_words=CHUNK_WORDS, overlap_words=OVERLAP_WORDS):
    """Turn the pages from extract_pages into a list of chunks.

    Each page is split on its own, so a chunk never covers two pages and its page
    number is always exact. Pages without text produce no chunks.
    """
    if not 0 <= overlap_words < chunk_words:
        raise ValueError("The overlap must be smaller than the chunk.")

    step = chunk_words - overlap_words
    chunks = []

    for page in pages:
        words = page["text"].split()
        for start in range(0, len(words), step):
            chunks.append(
                {
                    "text": " ".join(words[start : start + chunk_words]),
                    "file_name": page["file_name"],
                    "page_number": page["page_number"],
                }
            )
            if start + chunk_words >= len(words):
                break  # this chunk already reached the end of the page

    return chunks
