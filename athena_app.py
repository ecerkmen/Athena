import anthropic
import chromadb
import docx
import fitz
import os
import streamlit as st
from sentence_transformers import SentenceTransformer


@st.cache_resource
def load_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


model = load_model()
athena_data = os.path.join(os.path.dirname(os.path.abspath(__file__)), "athena_data")
os.makedirs(athena_data, exist_ok=True)

st.title("Athena")
mode = st.radio("What would you like to do?", ["Add Documents", "Ask a Question"])
if mode == "Add Documents":
    folder_name = st.text_input("Enter folder name: ").strip()
    uploaded_doc = st.file_uploader("Drag your document here: ", type=[".docx", ".pdf", ".txt"])
    if st.button("Upload"):
        if not folder_name or uploaded_doc is None:
            st.warning("Please enter a folder name and choose a document.")
            st.stop()

        folder_path = os.path.join(athena_data, "athena_train", folder_name)
        os.makedirs(folder_path, exist_ok=True)
        doc_path = os.path.join(folder_path, uploaded_doc.name)
        with open(doc_path, "wb") as file:
            file.write(uploaded_doc.read())

        if uploaded_doc.name.endswith(".txt"):
            with open(doc_path, "r", encoding="utf-8", errors="replace") as file:
                text = file.read()
        elif uploaded_doc.name.endswith(".docx"):
            doc = docx.Document(doc_path)
            text = "\n".join([para.text for para in doc.paragraphs])
        elif uploaded_doc.name.endswith(".pdf"):
            doc = fitz.Document(doc_path)
            text = "\n".join([page.get_text() for page in doc])

        new_chunks = []
        chunks = text.split("\n\n")

        for chunk in chunks:
            words = chunk.split()
            size = len(words)
            chunk_dict = {"source": folder_name, "text": chunk}

            if size > 200:
                for i in range(0, size - 50, 50):
                    sliced = words[i:i + 100]
                    window_dict = {"source": folder_name, "text": " ".join(sliced)}
                    new_chunks.append(window_dict)
            elif size >= 50:
                new_chunks.append(chunk_dict)

        if not new_chunks:
            st.warning("No paragraphs of 50 words or more were found in this document, so nothing was added.")
            st.stop()

        embeddings = model.encode([chunk["text"] for chunk in new_chunks])

        client = chromadb.PersistentClient(path=athena_data)
        collection = client.get_or_create_collection(name="athena")
        start = collection.count()
        collection.add(
            documents = [chunk["text"] for chunk in new_chunks],
            embeddings = embeddings,
            metadatas = [{"source": chunk["source"]} for chunk in new_chunks],
            ids = [str(i) for i in range(start, start + len(new_chunks))]
        )

        st.success("Document added")

elif mode == "Ask a Question":
    question = st.text_input("Enter question: ").strip()
    if st.button("Enter"):
        if not question:
            st.warning("Please enter a question.")
            st.stop()

        client = chromadb.PersistentClient(path=athena_data)
        collection = client.get_or_create_collection(name="athena")
        if collection.count() == 0:
            st.warning("There are no documents yet. Add some in \"Add Documents\" first.")
            st.stop()

        embedded = model.encode(question)
        chroma_results = collection.query(query_embeddings=[embedded], n_results=min(5, collection.count()))
        documents_list = chroma_results["documents"][0]
        context = "\n\n".join(documents_list)
        prompt = f"Context:\n{context}\n\nQuestion:\n{question}"

        client_ai = anthropic.Anthropic()
        response = client_ai.messages.create(
            model="claude-haiku-4-5-20251001",
            max_tokens=1024,
            system="Answer the question using only the context, which comes from the user's own documents. If the context does not contain the answer, say so.",
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        st.write(response.content[0].text)
