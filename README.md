
# 🔎 SourceLens AI – Multi-Source Local RAG

A locally running **Retrieval-Augmented Generation (RAG)** application that enables users to upload documents, add public webpage URLs, and ask questions based on the collected information.

Built using **Python, LangChain, ChromaDB, Streamlit, and Ollama**, SourceLens AI provides an AI-powered knowledge assistant that runs locally without requiring paid LLM APIs.

## ✨ Features

- **Multi-Format Document Support:** Upload PDF, DOCX, TXT, Markdown, and CSV files.
- **Webpage Ingestion:** Add public webpage URLs as knowledge sources.
- **Text Extraction:** Extract content from uploaded documents and webpages.
- **Text Chunking:** Split extracted content into smaller chunks for efficient retrieval.
- **Local Embeddings:** Generate embeddings using Nomic Embed Text.
- **Vector Database:** Store and retrieve document embeddings using ChromaDB.
- **AI-Powered Question Answering:** Generate context-based answers using Qwen 2.5 3B through Ollama.
- **Source Tracking:** View all indexed knowledge sources.
- **Source Filtering:** Retrieve information from selected sources.
- **Source Deletion:** Remove indexed sources from the knowledge base.
- **Local Execution:** Run the application locally without relying on paid LLM APIs.

## 🛠️ Tech Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| LLM | Qwen 2.5 3B |
| Embedding Model | Nomic Embed Text |
| LLM Runtime | Ollama |
| Vector Database | ChromaDB |
| Framework | LangChain |
| PDF Processing | PyPDF |
| DOCX Processing | python-docx |
| Web Extraction | BeautifulSoup, Requests |

## 📸 Screenshots

![SourceLens AI Screenshot 1](Screenshots/S1.png)

![SourceLens AI Screenshot 2](Screenshots/S2.png)

![SourceLens AI Screenshot 3](Screenshots/S3.png)

![SourceLens AI Screenshot 4](Screenshots/S4.png)

![SourceLens AI Screenshot 5](Screenshots/S5.png)

## 📁 Project Structure

    SourceLens-AI/
    ├── app.py
    ├── config.py
    ├── requirements.txt
    ├── README.md
    ├── .gitignore
    ├── core/
    │   ├── __init__.py
    │   ├── loaders.py
    │   ├── processor.py
    │   ├── vector_store.py
    │   └── rag_pipeline.py
    ├── data/
    │   ├── uploads/
    │   └── chroma_db/
    ├── sample_data/
    │   ├── sample.txt
    │   └── sample.csv
    └── Screenshots/
        ├── S1.png
        ├── S2.png
        ├── S3.png
        ├── S4.png
        └── S5.png
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Parnika215/SourceLens-AI.git
cd SourceLens-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama

Download and install Ollama:

https://ollama.com/

### 5. Download the Required Models

```bash
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your default browser.

## 🔄 How It Works

SourceLens AI follows a Retrieval-Augmented Generation workflow:

1. **Data Ingestion:** Upload supported documents or provide a public webpage URL.
2. **Text Extraction:** Extract text from uploaded documents and webpages.
3. **Text Chunking:** Split extracted content into smaller chunks using LangChain text splitters.
4. **Embedding Generation:** Convert text chunks into vector embeddings using Nomic Embed Text.
5. **Vector Storage:** Store embeddings and associated metadata in ChromaDB.
6. **Similarity Search:** Retrieve relevant chunks based on the user's question.
7. **Answer Generation:** Pass the retrieved context to Qwen 2.5 through Ollama to generate a grounded response.

## 🎯 Use Cases

- Asking questions about uploaded documents.
- Searching information across multiple knowledge sources.
- Retrieving information from technical documentation.
- Querying content extracted from public webpages.
- Creating a local knowledge assistant for personal documents.

## 🚀 Future Enhancements

- Conversational memory across multiple questions.
- Improved retrieval with reranking.
- OCR support for scanned PDFs.
- Advanced document analytics.
- Support for additional file formats.

## 🔒 Privacy

SourceLens AI is designed to run locally using Ollama and a local ChromaDB database. Documents and queries are processed within the local application setup rather than sent to a paid hosted LLM API.

## 👩‍💻 Author

**Parnika H S**

- GitHub: [Parnika215](https://github.com/Parnika215)
- LinkedIn: [Parnika H S](https://linkedin.com/in/parnika-h-s-baa712277)

---

⭐ If you find this project interesting, consider giving the repository a star!
