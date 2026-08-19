"""Retrieval-augmented context over the ./knowledge directory.

Research papers, coaching methodology notes, and program-design instructions
should be dropped as .txt or .md files under `knowledge/`. This module chunks
and embeds them into an in-memory FAISS index so the agent can ground program
generation in that material.
"""

import logging
from pathlib import Path
from typing import List, Optional

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings

from ..config import get_knowledge_base_path

_log = logging.getLogger(__name__)


def load_docs(folder_path: Optional[Path] = None) -> List[Document]:
    if folder_path is None:
        folder_path = get_knowledge_base_path()
    if not folder_path.is_dir():
        _log.warning("Knowledge base path does not exist or is not a directory: %s", folder_path)
        return []
    docs = []
    for path in folder_path.rglob("*"):
        # Skip README files: these document the folder itself, not coaching
        # or nutrition content, and shouldn't be embedded/retrieved.
        if path.suffix.lower() in {".txt", ".md"} and path.stem.lower() != "readme":
            text = path.read_text(encoding="utf-8")
            docs.append(
                Document(
                    page_content=text,
                    metadata={"source": str(path.relative_to(folder_path))},
                )
            )
    return docs


def build_vectorstore(folder_path: Optional[Path] = None) -> Optional[FAISS]:
    """Build the FAISS index from `knowledge/`. Returns None if no knowledge
    files exist yet, so callers can skip retrieval (and avoid an OpenAI call)
    until content has been added."""
    docs = load_docs(folder_path)
    if not docs:
        return None

    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents(docs)

    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    return FAISS.from_documents(chunks, embeddings)


def retrieve_context(vectorstore: Optional[FAISS], query: str, k: int = 6) -> str:
    """Return the top-k relevant knowledge chunks for a query, concatenated
    with their source file for traceability. Returns "" if there is no
    vectorstore (e.g. `knowledge/` is empty)."""
    if vectorstore is None:
        return ""
    docs = vectorstore.similarity_search(query, k=k)
    return "\n\n---\n\n".join(
        f"Source: {d.metadata.get('source')}\n{d.page_content}" for d in docs
    )
