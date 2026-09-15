# Secure Enterprise RAG Assistant

An end-to-end **Retrieval-Augmented Generation (RAG)** application that allows users to upload a PDF and ask questions based only on the information in that document. It is built using **Google Gemini**, **ChromaDB**, and **Streamlit**, with clear rules to reduce hallucinations and show the sources used.

The application provides document-based Q&A with a strict approach to hallucinations. If the answer is not available in the document, the assistant clearly says so instead of making up an answer.

---

## Overview

This project implements a complete RAG pipeline:

1. A user uploads a PDF through the sidebar.
2. The document is read, split into smaller chunks, and stored in a vector database.
3. The user's question is converted into an embedding and compared with the document chunks.
4. The most relevant chunks are added to a controlled prompt sent to the LLM.
5. The model answers only using the retrieved context and cites the chunk used. If the answer is not available, it refuses to answer.

The goal was to build a practical RAG application instead of a basic demo, with clear guardrails, consistent responses, and visible source information.

---

## Features

- **Semantic Search** — Uses Google's `gemini-embedding-001` model to convert document chunks and user questions into embeddings for similarity search.
- **Anti-Hallucination Guardrails** — A strict system prompt tells the model to answer only from the retrieved context. `temperature=0.0` is used for more consistent output. If the answer is not in the document, the model must say so instead of guessing.
- **Source Citation** — Every answer includes the chunk number used, such as `[Chunk 2]`. The retrieved chunks can also be viewed in an expandable section for checking the answer.
- **Ephemeral Vector Database** — Each session creates a new in-memory ChromaDB instance using `EphemeralClient()`. Documents are indexed during the session without permanent storage or sharing data between sessions.
- **Graceful Failure Handling** — API calls include error handling so that a failed request shows a clear error message instead of crashing the application.

---

## Tech Stack

| Layer | Technology |
|---|---|
| UI / App Framework | [Streamlit](https://streamlit.io/) |
| LLM | Google Gemini (`gemini-3.6-flash`) |
| Embeddings | Google Gemini (`gemini-embedding-001`) |
| Vector Database | [ChromaDB](https://www.trychroma.com/) (ephemeral, in-memory) |
| Text Chunking | LangChain's `RecursiveCharacterTextSplitter` |
| PDF Parsing | `pypdf` |
| Config / Secrets | `python-dotenv` |

---

## How It Works (Architecture)

```text
PDF Upload
    │
    ▼
pypdf → extract raw text
    │
    ▼
RecursiveCharacterTextSplitter → chunk_size=500, overlap=100
    │
    ▼
Gemini Embeddings (gemini-embedding-001) → vector representations
    │
    ▼
ChromaDB (ephemeral, in-memory) → indexed chunks
    │
    ▼
User Question ──► Embedded ──► Top-3 similar chunks retrieved
    │
    ▼
Guardrailed Prompt (system instruction + context + question)
    │
    ▼
Gemini 3.6 Flash (temperature=0.0) → grounded answer + chunk citation
    │
    ▼
Streamlit Chat UI → answer + expandable source chunks

## Guardrail Design

The system prompt applies three main rules:

1. **Context-only answering** — The model cannot use outside knowledge or make assumptions.
2. **Explicit refusal** — If the answer is not available in the retrieved context, the model must respond: *"I cannot answer this based on the provided documents."*
3. **Inline citation** — Every claim must include the chunk it came from, such as `[Chunk 1]`.

This was tested using three types of questions:

| Test Type | Example Question | Expected Behavior |
|---|---|---|
| **In-scope** | A question directly answered in the uploaded PDF | Correct answer with a `[Chunk X]` citation |
| **Out-of-scope** | "Who won the World Cup in 2022?" | Explicit refusal with no hallucination |
| **Ambiguous** | "What is the policy?" | Uses information from the top 3 retrieved chunks |

## Project Structure

```text
RAG_Application/
│
├── app.py              # Main Streamlit application
├── requirements.txt    # Python dependencies
├── .env                # API keys (not committed)
├── .gitignore          # Excludes venv, .env, and local DB files
└── README.md           # This file

## How to Run Locally

### 1. Clone the repository
```bash
git clone [https://github.com/Aryan-0042/RAG_Application.git](https://github.com/Aryan-0042/RAG_Application.git)
cd RAG_Application

### 2. Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

### 3. Install dependencies
pip install -r requirements.txt

### 4. Add your API key
Create a .env file in the project root:
GEMINI_API_KEY=your_actual_api_key_here

### 5. Run the app
streamlit run app.py
The app will open at http://localhost:8501.

---

## Usage

1. Upload a PDF, such as an employee handbook, research paper, or policy document, from the sidebar.
2. Wait for the "Indexed N chunks successfully!" confirmation.
3. Ask a question using the chat box.
4. Review the answer and expand "View Retrieved Sources" to see the chunks used to generate the answer.

---

## Design Decisions & Trade-offs

- **Ephemeral over persistent storage:** The application uses temporary in-memory storage to keep sessions separate and avoid storing document content permanently. This is useful when working with potentially sensitive documents.
- **Temperature 0.0:** A temperature of 0.0 is used to make responses more consistent and reduce creative or unsupported answers. This is more suitable for document Q&A where accuracy is more important than creative wording.
- **Top-3 retrieval:** Retrieving the top 3 chunks gives the model enough information to answer and combine relevant details while keeping the amount of context small for faster and cheaper requests.

---

## Possible Future Improvements

- Support multiple PDFs in a single session.
- Add an optional persistent vector database for returning users.
- Stream LLM responses token-by-token for faster user feedback.
- Add automatic evaluation of guardrail performance using a set of test questions.

---

## Author

Made by Aryan as part of the BE Practical Training.