# Athena 🦉
**A local RAG (Retrieval-Augmented Generation) system for your research and study notes.**

Athena lets you ask questions and get answers — not from the internet, but from your own documents. Feed it your lecture notes, papers, and research files, and it will retrieve the most relevant parts to answer your questions using Claude AI.

Athena runs as a small app in your browser. You don't need to use the terminal beyond starting it.

Built with Python · Streamlit · ChromaDB · sentence-transformers · Anthropic API

---

## What it does

- Takes your `.txt`, `.pdf`, and `.docx` files, sorted into subject folders you name
- Breaks them into chunks and converts them into vector embeddings
- Stores the documents and their embeddings locally on your machine
- Takes your question, finds the most relevant chunks from your documents, and generates an answer using Claude, based only on those chunks

---

## Who it's for

- Graduate and PhD students with large volumes of notes and papers
- Researchers who want to query their own corpus instead of relying on general AI
- Anyone who needs to navigate through large amounts of personal documents

---

## Requirements

- Python 3.11 (important — do not use 3.12 or later)
- An Anthropic API key (get one at [platform.claude.com](https://platform.claude.com) — requires a minimum $5 credit purchase)

---

## Installation

**1. Clone the repository**

```
git clone https://github.com/ecerkmen/Athena.git
cd Athena
```

**2. Install the required libraries**

```
pip install streamlit sentence-transformers chromadb pymupdf python-docx anthropic
```

**3. Set your Anthropic API key**

In your terminal, run the following (replace the value with your actual key):

On Windows (PowerShell):
```
$env:ANTHROPIC_API_KEY="your-api-key-here"
```

On Mac/Linux:
```
export ANTHROPIC_API_KEY="your-api-key-here"
```

> Important: you must do this every time you open a new terminal window before starting Athena. The key is not saved permanently.

---

## How to use

**Start the app** from inside the `Athena` folder, in the same terminal where you set the API key:

```
streamlit run athena_app.py
```

Athena opens in your browser. The first start takes a few seconds while the embedding model loads.

### Add documents

1. Choose **Add Documents**.
2. Type a subject folder name (e.g. `Machine Learning`, `Thesis`, `History`). Use the same name again to add more documents to that subject.
3. Drag a `.txt`, `.pdf`, or `.docx` file into the upload box and click **Upload**.

Athena saves a copy of the file (your original stays where it is), splits it into chunks, and adds them to your collection. Each upload adds only the new document; nothing already in your collection is processed again.

### Ask a question

1. Choose **Ask a Question**.
2. Type your question in plain language and click **Enter**.

Example questions:
- `What are the main challenges of BPE tokenization for agglutinative languages?`
- `Summarize the methodology in my paper on transfer learning`
- `What did my notes say about attention mechanisms?`

---

## Important notes

- Your documents and the vector database are stored locally, in the `athena_data/` folder next to `athena_app.py`. This folder is excluded from git.
- When you ask a question, the question and the five most relevant chunks from your documents are sent to the Anthropic API to generate the answer. Your full documents are not sent.
- Uploading the same file twice adds its chunks twice.
- Paragraphs shorter than 50 words are skipped, so very short documents may add nothing.
- Scanned PDFs (images of pages) contain no text Athena can read.
- Supported file types: `.txt`, `.pdf`, `.docx`

---

## Project structure

```
Athena/
├── athena_app.py      # the app: adding documents (chunking, embedding, storage) and answering questions
├── athena_data/       # created on first run: your documents and the vector database (not in the repository)
├── LICENSE
└── README.md
```

---

## Built by

Ece Erkmen (github.com/ecerkmen)

Claude (Anthropic): architectural guidance and Socratic mentorship throughout development, and this README. An independent project. Not affiliated with or endorsed by Anthropic.
