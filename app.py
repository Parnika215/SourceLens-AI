
import streamlit as st

from pathlib import Path

from config import (
    UPLOAD_DIR,
    SUPPORTED_EXTENSIONS,
    MAX_FILE_SIZE_MB,
    TOP_K
)

from core.loaders import (
    load_file,
    load_website
)

from core.processor import split_documents

from core.vector_store import (
    add_to_vector_store,
    get_all_sources,
    delete_source
)

from core.rag_pipeline import ask_question


# ====================================
# 1. PAGE CONFIGURATION
# ====================================

st.set_page_config(
    page_title="SourceLens AI",
    page_icon="🔎",
    layout="wide"
)

st.title("🔎 SourceLens AI")

st.markdown(
    """
    ### Your private multi-source AI assistant

    Upload documents, connect websites and ask
    questions using locally running AI models.
    """
)

st.caption(
    "Powered by Ollama + LangChain + ChromaDB"
)


# ====================================
# 2. SESSION STATE
# ====================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# ====================================
# 3. HELPER FUNCTIONS
# ====================================

def process_documents(documents):

    chunks = split_documents(documents)

    count = add_to_vector_store(chunks)

    return count


def ingest_uploaded_file(uploaded_file):

    file_name = Path(uploaded_file.name).name

    extension = Path(file_name).suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:

        raise ValueError(
            "Unsupported file format."
        )

    file_bytes = uploaded_file.getvalue()

    if len(file_bytes) > MAX_FILE_SIZE_MB * 1024 * 1024:

        raise ValueError(
            f"Maximum file size is {MAX_FILE_SIZE_MB} MB."
        )

    documents = load_file(
        file_name,
        file_bytes
    )

    # Save a copy of the uploaded document
    save_path = UPLOAD_DIR / file_name

    save_path.write_bytes(file_bytes)

    return process_documents(documents)


def ingest_website(url):

    documents = load_website(url)

    return process_documents(documents)


def format_evidence(documents):

    evidence = []

    for index, doc in enumerate(
        documents,
        start=1
    ):

        metadata = doc.metadata

        if "page" in metadata:

            location = (
                f"Page {metadata['page']}"
            )

        elif "row" in metadata:

            location = (
                f"Row {metadata['row']}"
            )

        else:

            location = "Document / Website"

        evidence.append({
            "source_name": metadata.get(
                "source_name",
                "Unknown"
            ),
            "source_type": metadata.get(
                "source_type",
                "unknown"
            ),
            "location": location,
            "content": doc.page_content
        })

    return evidence


# ====================================
# 4. SIDEBAR
# ====================================

st.sidebar.title("⚙️ Knowledge Base")

try:

    sources = get_all_sources()

except Exception as error:

    st.error(
        f"Unable to connect to the vector database: {error}"
    )

    st.stop()


st.sidebar.metric(
    "Indexed sources",
    len(sources)
)


# ====================================
# 5. SOURCE FILTER
# ====================================

source_options = {
    "All sources": "ALL"
}

for source in sources:

    label = (
        f"{source['source_name']} "
        f"({source['source_type']})"
    )

    source_options[label] = source["source_id"]


selected_label = st.sidebar.selectbox(
    "Search within",
    list(source_options.keys())
)

selected_source_id = source_options[
    selected_label
]


# ====================================
# 6. TOP-K SETTING
# ====================================

top_k = st.sidebar.slider(
    "Number of retrieved chunks",
    min_value=1,
    max_value=10,
    value=TOP_K
)


# ====================================
# 7. DELETE SOURCES
# ====================================

if sources:

    st.sidebar.divider()

    st.sidebar.subheader("Manage sources")

    delete_options = {
        (
            f"{source['source_name']} "
            f"({source['source_type']})"
        ): source["source_id"]
        for source in sources
    }

    delete_label = st.sidebar.selectbox(
        "Choose a source",
        list(delete_options.keys()),
        key="delete_source"
    )

    if st.sidebar.button(
        "🗑️ Delete selected source",
        use_container_width=True
    ):

        source_id = delete_options[delete_label]

        deleted_count = delete_source(
            source_id
        )

        st.sidebar.success(
            f"Deleted {deleted_count} chunks."
        )

        st.rerun()


# ====================================
# 8. FILE UPLOAD
# ====================================

st.header("1. Upload documents")

uploaded_files = st.file_uploader(
    "Choose your documents",
    type=[
        "pdf",
        "docx",
        "txt",
        "md",
        "csv"
    ],
    accept_multiple_files=True
)
# DEBUG: Check which files Streamlit detects

if uploaded_files:
    st.write("Detected files:")

    for file in uploaded_files:
        st.write(file.name)
else:
    st.warning("No files detected.")

if st.button(
    "📥 Index documents",
    disabled=not uploaded_files
):

    indexing_successful = False

    for uploaded_file in uploaded_files:

        try:

            with st.spinner(
                f"Processing {uploaded_file.name}..."
            ):

                count = ingest_uploaded_file(
                    uploaded_file
                )

            st.success(
                f"{uploaded_file.name}: "
                f"{count} chunks indexed."
            )

            indexing_successful = True

        except Exception as error:

            st.error(
                f"{uploaded_file.name}: {error}"
            )

    # Refresh only if indexing succeeded
    if indexing_successful:
        st.rerun()


# ====================================
# 9. WEBSITE INGESTION
# ====================================

st.divider()

st.header("2. Add a website")

with st.form("website_form"):

    website_url = st.text_input(
        "Enter a public webpage URL",
        placeholder="https://example.com/documentation"
    )

    submit_url = st.form_submit_button(
        "🌐 Index website"
    )

    if submit_url:

        if not website_url.strip():

            st.warning(
                "Please enter a website URL."
            )

        else:

            try:

                with st.spinner(
                    "Extracting website content..."
                ):

                    count = ingest_website(
                        website_url.strip()
                    )

                st.success(
                    f"Website indexed successfully. "
                    f"{count} chunks created."
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Website ingestion failed: {error}"
                )


# ====================================
# 10. DISPLAY KNOWLEDGE BASE
# ====================================

st.divider()

st.header("3. Indexed knowledge sources")

if sources:

    st.dataframe(
        [
            {
                "Source": source["source_name"],
                "Type": source["source_type"],
                "Source ID": source["source_id"][:12]
            }
            for source in sources
        ],
        use_container_width=True,
        hide_index=True
    )

else:

    st.info(
        "Your knowledge base is empty. "
        "Upload a document or add a website."
    )


# ====================================
# 11. CHAT INTERFACE
# ====================================

st.divider()

st.header("4. Chat with your documents")

st.caption(
    "Ask questions across your indexed knowledge base."
)


# Clear conversation
if st.button("🧹 Clear chat"):

    st.session_state.messages = []

    st.rerun()


# Display conversation history
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("sources"):

            with st.expander(
                "📚 View retrieved evidence"
            ):

                for index, source in enumerate(
                    message["sources"],
                    start=1
                ):

                    st.markdown(
                        f"**Source {index}: "
                        f"{source['source_name']}**"
                    )

                    st.caption(
                        f"{source['source_type']} | "
                        f"{source['location']}"
                    )

                    st.write(
                        source["content"]
                    )

                    st.divider()


# ====================================
# 12. QUESTION ANSWERING
# ====================================

question = st.chat_input(
    "Ask something about your documents..."
)


if question:

    if not sources:

        st.warning(
            "Please upload and index documents first."
        )

    else:

        # Display user question
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):

            st.markdown(question)

        # Generate response
        with st.chat_message("assistant"):

            try:

                with st.spinner(
                    "Searching documents and generating answer..."
                ):

                    result = ask_question(
                        question=question,
                        source_id=selected_source_id,
                        top_k=top_k
                    )

                answer = result["answer"]

                evidence = format_evidence(
                    result["sources"]
                )

                st.markdown(answer)

                # Show evidence
                if evidence:

                    with st.expander(
                        "📚 View retrieved evidence"
                    ):

                        for index, item in enumerate(
                            evidence,
                            start=1
                        ):

                            st.markdown(
                                f"**Source {index}: "
                                f"{item['source_name']}**"
                            )

                            st.caption(
                                f"{item['source_type']} | "
                                f"{item['location']}"
                            )

                            st.write(
                                item["content"]
                            )

                            st.divider()

                # Store assistant response
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": evidence
                })

            except Exception as error:

                st.error(
                    f"Error generating answer: {error}"
                )
