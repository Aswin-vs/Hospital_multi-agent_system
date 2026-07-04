import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
import sys
sys.path.append(os.path.join(os.path.dirname(__file__), "..", ".."))
from app.config import settings

def ingest_knowledge_base():
    kb_dir = os.path.join(os.path.dirname(__file__), "..", "..", "knowledge_base")
    print(f"Loading documents from: {kb_dir}")
    
    # We use TextLoader for .md files
    loader = DirectoryLoader(kb_dir, glob="**/*.md", loader_cls=TextLoader)
    documents = loader.load()
    
    # Chunking: ~300 tokens, 50 overlap -> roughly 1200 chars / 200 overlap
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    
    # Use HuggingFace MiniLM
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Persist to Chroma
    persist_dir = os.path.abspath(settings.chroma_persist_dir)
    print(f"Persisting vector store to: {persist_dir}")
    
    vectorstore = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_dir
    )
    print(f"Successfully ingested {len(documents)} documents into {len(chunks)} chunks.")

if __name__ == "__main__":
    ingest_knowledge_base()
