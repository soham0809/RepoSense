import os
import sys
sys.path.append('/app/shared')
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.chains import RetrievalQA
from .gemini_client import GeminiLLM
import logging

logger = logging.getLogger(__name__)

CHROMA_DIR = os.getenv("CHROMA_DIR", "/data/chroma")
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-1.5-flash")


def get_retriever(collection: str, top_k: int):
    """Get vector store retriever for document search"""
    try:
        embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
        vs = Chroma(
            collection_name=collection,
            persist_directory=CHROMA_DIR,
            embedding_function=embeddings,
        )
        return vs.as_retriever(search_kwargs={"k": top_k})
    except Exception as e:
        logger.error(f"Failed to create retriever: {str(e)}")
        raise


def get_chain(collection: str, top_k: int, temperature: float):
    """Create RAG chain with Gemini LLM and vector retriever"""
    try:
        retriever = get_retriever(collection, top_k)
        llm = GeminiLLM(model=GEMINI_MODEL, temperature=temperature)
        
        chain = RetrievalQA.from_chain_type(
            llm=llm,
            retriever=retriever,
            chain_type="stuff",
            return_source_documents=True,  # Enable source documents for better responses
        )
        return chain
    except Exception as e:
        logger.error(f"Failed to create RAG chain: {str(e)}")
        raise


def query_with_sources(collection: str, question: str, top_k: int = 6, temperature: float = 0.1):
    """Query with source document information"""
    try:
        chain = get_chain(collection, top_k, temperature)
        result = chain.invoke({"query": question})
        
        answer = result.get("result") or result.get("answer") or ""
        sources = result.get("source_documents", [])
        
        # Format source information
        source_info = []
        for doc in sources:
            source_info.append({
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "metadata": doc.metadata
            })
        
        return {
            "answer": answer,
            "sources": source_info,
            "collection": collection,
            "top_k": top_k
        }
    except Exception as e:
        logger.error(f"Query failed: {str(e)}")
        raise
