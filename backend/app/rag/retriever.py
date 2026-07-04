import os
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from app.config import settings

def get_vectorstore():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    persist_dir = os.path.abspath(settings.chroma_persist_dir)
    return Chroma(
        persist_directory=persist_dir,
        embedding_function=embeddings
    )

def retrieve_faq(query: str, distance_threshold: float = 1.2) -> list:
    """
    Retrieves relevant chunks, but filters out ones below similarity threshold.
    Chroma uses L2 distance by default. Lower distance = higher similarity.
    Typically, distance < 1.2 indicates a reasonable match for MiniLM.
    """
    vectorstore = get_vectorstore()
    
    # similarity_search_with_score returns list of (Document, float_score)
    results = vectorstore.similarity_search_with_score(query, k=4)
    
    # Filter by distance (L2 distance threshold)
    valid_results = [doc for doc, score in results if score < distance_threshold]
    return valid_results
