
from langchain_ollama import OllamaEmbeddings
from langchain_chroma import Chroma

from config import (
    OLLAMA_BASE_URL,
    EMBEDDING_MODEL,
    CHROMA_DIR,
    COLLECTION_NAME
)


def get_embeddings():

    return OllamaEmbeddings(
        model=EMBEDDING_MODEL,
        base_url=OLLAMA_BASE_URL
    )


def get_vector_store():

    embeddings = get_embeddings()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
        persist_directory=str(CHROMA_DIR)
    )

    return vector_store


def add_to_vector_store(chunks):

    if not chunks:
        return 0

    vector_store = get_vector_store()

    source_id = chunks[0].metadata["source_id"]

    # Check whether this source was indexed previously
    existing = vector_store.get(
        where={
            "source_id": source_id
        }
    )

    existing_ids = existing.get("ids", [])

    # Remove old chunks when re-indexing
    if existing_ids:

        vector_store.delete(
            ids=existing_ids
        )

    # Generate deterministic IDs
    ids = [
        (
            f"{source_id}_"
            f"{chunk.metadata['chunk_index']}"
        )
        for chunk in chunks
    ]

    # Generate embeddings and store documents
    vector_store.add_documents(
        documents=chunks,
        ids=ids
    )

    return len(chunks)


def get_all_sources():

    vector_store = get_vector_store()

    result = vector_store.get(
        include=["metadatas"]
    )

    sources = {}

    for metadata in result.get("metadatas", []):

        source_id = metadata.get("source_id")

        if source_id and source_id not in sources:

            sources[source_id] = {
                "source_id": source_id,
                "source_name": metadata.get(
                    "source_name",
                    "Unknown"
                ),
                "source_type": metadata.get(
                    "source_type",
                    "unknown"
                )
            }

    return list(sources.values())


def delete_source(source_id):

    vector_store = get_vector_store()

    existing = vector_store.get(
        where={
            "source_id": source_id
        }
    )

    ids = existing.get("ids", [])

    if ids:

        vector_store.delete(
            ids=ids
        )

    return len(ids)
