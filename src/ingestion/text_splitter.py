import re


def _split_text(
    text: str,
    chunk_size: int,
    chunk_overlap: int
) -> list[str]:
    """Split text by words while preserving the requested overlap."""

    words = text.split()
    chunks = []
    current_words = []
    current_length = 0

    for word in words:
        added_length = len(word) + (1 if current_words else 0)

        if current_words and current_length + added_length > chunk_size:
            chunks.append(" ".join(current_words))

            overlap_words = []
            overlap_length = 0

            for previous_word in reversed(current_words):
                extra_length = len(previous_word) + (
                    1 if overlap_words else 0
                )

                if overlap_length + extra_length > chunk_overlap:
                    break

                overlap_words.insert(0, previous_word)
                overlap_length += extra_length

            current_words = overlap_words
            current_length = overlap_length

            added_length = len(word) + (
                1 if current_words else 0
            )

        current_words.append(word)
        current_length += added_length

    if current_words:
        chunks.append(" ".join(current_words))

    return chunks


def _split_into_sections(text: str) -> list[tuple[str, str]]:
    """Separate numbered sections while preserving their headings."""

    sections = []
    current_heading = "Introduction"
    current_lines = []
    found_heading = False

    for line in text.splitlines():
        line = line.strip()

        if not line:
            continue

        if re.match(r"^\d+\.\s+\S", line):
            if current_lines:
                sections.append((
                    current_heading,
                    "\n".join(current_lines)
                ))

            current_heading = line
            current_lines = [line]
            found_heading = True
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((
            current_heading,
            "\n".join(current_lines)
        ))

    if not found_heading:
        return []

    return sections


def split_documents(
    documents: list[dict],
    chunk_size: int = 800,
    chunk_overlap: int = 150
) -> list[dict]:
    """
    Split documents using section-aware chunking.

    Numbered sections are kept separate. Oversized sections
    are split further using word boundaries and overlap.
    """

    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size")

    chunks = []

    for document in documents:
        text = document["text"].strip()
        metadata = document["metadata"]

        if not text:
            continue

        sections = _split_into_sections(text)

        if sections:
            for section_name, section_text in sections:
                section_chunks = _split_text(
                    section_text,
                    chunk_size,
                    chunk_overlap
                )

                for chunk_text in section_chunks:
                    chunks.append({
                        "text": chunk_text,
                        "metadata": {
                            **metadata,
                            "chunk_id": len(chunks),
                            "section": section_name
                        }
                    })

        else:
            normal_chunks = _split_text(
                text,
                chunk_size,
                chunk_overlap
            )

            for chunk_text in normal_chunks:
                chunks.append({
                    "text": chunk_text,
                    "metadata": {
                        **metadata,
                        "chunk_id": len(chunks)
                    }
                })

    return chunks
