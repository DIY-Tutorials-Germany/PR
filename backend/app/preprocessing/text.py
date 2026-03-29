"""Text preprocessing — tokenization and chunking."""

import re

import structlog

logger = structlog.stdlib.get_logger()


async def tokenize_text(text: str, max_length: int = 512) -> list[int]:
    """Simple tokenizer that converts text to integer token IDs.

    Uses a basic whitespace + subword approach. For production, replace
    with a proper tokenizer (e.g., tiktoken or HuggingFace tokenizers).

    Args:
        text: Input text content.
        max_length: Maximum number of tokens.

    Returns:
        List of integer token IDs.
    """
    # Simple word-level tokenization with hash-based IDs
    text = text.lower().strip()
    words = re.findall(r"\b\w+\b", text)
    tokens = [hash(word) % 50000 for word in words[:max_length]]
    logger.info("text_tokenized", original_words=len(words), tokens=len(tokens))
    return tokens


async def chunk_text(text: str, chunk_size: int = 200) -> list[str]:
    """Split text into chunks of approximately equal word count.

    Args:
        text: Input text content.
        chunk_size: Target number of words per chunk.

    Returns:
        List of text chunks.
    """
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i : i + chunk_size])
        chunks.append(chunk)
    return chunks


async def read_text_file(file_path: str) -> str:
    """Read text content from a file (supports .txt and basic .pdf stub)."""
    with open(file_path, encoding="utf-8", errors="ignore") as f:
        return f.read()
