import streamlit as st
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

from langchain_ollama import ChatOllama

st.set_page_config(page_title="PDF Knowledge Base")

st.title("📚 PDF Knowledge Base Chatbot")
st.write("Upload a PDF and ask questions about it.")

uploaded_file = st.file_uploader(
    "Choose a PDF file",
    type="pdf"
)

if uploaded_file is not None:

    st.success(f"Uploaded: {uploaded_file.name}")

    # Read PDF
    pdf_reader = PdfReader(uploaded_file)

    text = ""

    for page in pdf_reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    # Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_text(text)

    st.subheader("Chunk Information")
    st.write(f"Total Chunks: {len(chunks)}")

    if chunks:
        st.text_area(
            "First Chunk",
            chunks[0],
            height=250
        )

    # Create embeddings
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    # Create FAISS vector store
    vector_store = FAISS.from_texts(
        chunks,
        embedding=embeddings
    )

    st.success("FAISS Vector Database Created!")

    # User Question
    question = st.text_input(
        "Ask a question about the PDF"
    )

    if question:

        with st.spinner("Searching document and generating answer..."):

            # Retrieve relevant chunks
            docs = vector_store.similarity_search(
                question,
                k=3
            )

            context = "\n\n".join(
                [doc.page_content for doc in docs]
            )

            # Local LLM
            llm = ChatOllama(
                model="llama3.2"
            )

            prompt = f"""
You are a helpful PDF assistant.

Answer the user's question ONLY using the information provided in the context.

If the answer is not present in the context, say:
'I could not find that information in the document.'

Context:
{context}

Question:
{question}

Answer:
"""

            response = llm.invoke(prompt)

            st.subheader("Answer")
            st.write(response.content)

            with st.expander("View Retrieved Chunks"):
                for i, doc in enumerate(docs, start=1):
                    st.markdown(f"### Chunk {i}")
                    st.write(doc.page_content)