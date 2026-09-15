import os

import streamlit as st
import chromadb

from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from dotenv import load_dotenv

from google import genai
from google.genai import types


load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("GEMINI_API_KEY is missing. Add it to your .env file.")
    st.stop()

gemini = genai.Client(api_key=api_key)


class GeminiEmbeddings(EmbeddingFunction):
    def __call__(self, texts: Documents) -> Embeddings:
        result = gemini.models.embed_content(
            model="gemini-embedding-001",
            contents=texts
        )

        return [item.values for item in result.embeddings]


st.set_page_config(
    page_title="Enterprise RAG Assistant",
    layout="wide"
)

st.title("Secure Enterprise Document RAG")

st.write(
    "Upload a PDF and ask questions about its content. "
    "The assistant answers using the document and shows the sources used."
)


if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "document_collection" not in st.session_state:
    st.session_state.document_collection = None


with st.sidebar:
    st.header("Document Upload")

    pdf_file = st.file_uploader(
        "Choose a PDF file",
        type=["pdf"]
    )

    if pdf_file is not None and st.session_state.document_collection is None:

        with st.spinner("Reading and preparing the document..."):

            pdf_reader = PdfReader(pdf_file)

            document_text = ""

            for page in pdf_reader.pages:
                page_text = page.extract_text()

                if page_text:
                    document_text += page_text + "\n"

            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=500,
                chunk_overlap=100
            )

            text_parts = text_splitter.split_text(document_text)

            vector_db = chromadb.EphemeralClient()

            document_collection = vector_db.get_or_create_collection(
                name="document_data",
                embedding_function=GeminiEmbeddings()
            )

            chunk_ids = [
                f"chunk_{number}"
                for number in range(len(text_parts))
            ]

            chunk_info = [
                {
                    "source": pdf_file.name,
                    "chunk": number
                }
                for number in range(len(text_parts))
            ]

            document_collection.add(
                documents=text_parts,
                ids=chunk_ids,
                metadatas=chunk_info
            )

            st.session_state.document_collection = document_collection

            st.success(
                f"Indexed {len(text_parts)} chunks successfully!"
            )


for message in st.session_state.chat_history:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if "sources" in message:

            with st.expander("View Retrieved Sources"):

                for item in message["sources"]:
                    st.info(item)


question = st.chat_input("Ask something about your document")

if question:

    if st.session_state.document_collection is None:
        st.warning("Please upload a PDF first.")
        st.stop()

    st.session_state.chat_history.append(
        {
            "role": "user",
            "content": question
        }
    )

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Generating answer..."):

            search_result = st.session_state.document_collection.query(
                query_texts=[question],
                n_results=3
            )

            matching_chunks = search_result["documents"][0]

            context_parts = []
            sources = []

            for number, text in enumerate(matching_chunks, start=1):

                context_parts.append(
                    f"[Chunk {number}]\n{text}"
                )

                sources.append(
                    f"Chunk {number}: {text}"
                )

            context = "\n\n".join(context_parts)

            rules = (
                "You are a strict document question-answering assistant. "
                "Answer the user's question only using the provided context. "
                "Do not use outside knowledge, assumptions, or guesses. "
                "If the answer is not present in the context, say exactly: "
                "'I cannot answer this based on the provided documents.' "
                "Do not invent information. "
                "Whenever you use information from the context, include the "
                "corresponding chunk citation such as [Chunk 1]."
            )

            prompt_text = (
                f"Context:\n\n{context}\n\n"
                f"Question: {question}"
            )

            try:

                answer_result = gemini.models.generate_content(
                    model="gemini-3.6-flash",
                    contents=prompt_text,
                    config=types.GenerateContentConfig(
                        system_instruction=rules,
                        temperature=0.0
                    )
                )

                answer = answer_result.text

            except Exception as error:

                answer = (
                    f"An error occurred while generating the answer: {error}"
                )

            st.markdown(answer)

            with st.expander("View Retrieved Sources"):

                for source in sources:
                    st.info(source)

            st.session_state.chat_history.append(
                {
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                }
            )