#!/usr/bin/env python
import argparse
import os
import sys
from pathlib import Path
from typing import List

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.progress import track

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter

console = Console()

SUPPORTED_GLOBS = [
    "**/*.py",
    "**/*.js",
    "**/*.ts",
    "**/*.jsx",
    "**/*.tsx",
    "**/*.md",
    "**/*.json",
    "**/*.yml",
    "**/*.yaml",
    "**/*.go",
    "**/*.rb",
    "**/*.java",
    "**/*.cs",
]


def load_documents(input_dir: str) -> List:
    loaders = []
    # Use DirectoryLoader per glob; it respects .gitignore when use_regex=False (we'll filter ourselves)
    for pattern in SUPPORTED_GLOBS:
        loaders.append(
            DirectoryLoader(
                input_dir,
                glob=pattern,
                loader_cls=TextLoader,
                loader_kwargs={"autodetect_encoding": True},
                show_progress=True,
                use_multithreading=True,
                recursive=True,
            )
        )

    docs = []
    for loader in loaders:
        try:
            docs.extend(loader.load())
        except Exception as e:
            console.print(f"[yellow]Warning[/]: loader failed: {e}
")
    return docs


def chunk_documents(docs: List, chunk_size: int, chunk_overlap: int):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        length_function=len,
        is_separator_regex=False,
    )
    return splitter.split_documents(docs)


def build_embeddings(model_name: str):
    # Runs locally (no API key needed)
    return HuggingFaceEmbeddings(model_name=model_name)


def persist_chunks(chunks, persist_dir: str, collection_name: str, embeddings):
    os.makedirs(persist_dir, exist_ok=True)
    # Add helpful source metadata
    for i, c in enumerate(chunks):
        md = c.metadata or {}
        src = md.get("source") or md.get("file_path")
        if src:
            md["source"] = str(src)
        md["chunk_id"] = i
        c.metadata = md

    vector_store = Chroma(
        collection_name=collection_name,
        persist_directory=persist_dir,
        embedding_function=embeddings,
    )

    # Insert with batching
    batch_size = 128
    for i in track(range(0, len(chunks), batch_size), description="Indexing chunks"):
        batch = chunks[i : i + batch_size]
        vector_store.add_documents(batch)
        vector_store.persist()

    return vector_store


def parse_args():
    p = argparse.ArgumentParser(
        description="InsightSphere CLI: Ingest a local code folder into ChromaDB"
    )
    p.add_argument("input_dir", help="Path to the local repository or folder")
    p.add_argument(
        "--persist-dir",
        default=str(Path(__file__).parent / "vectorstore"),
        help="Directory to persist Chroma vector DB",
    )
    p.add_argument(
        "--collection",
        default="insightsphere_codebase",
        help="Chroma collection name",
    )
    p.add_argument(
        "--embed-model",
        default="sentence-transformers/all-MiniLM-L6-v2",
        help="HuggingFace sentence-transformers model name",
    )
    p.add_argument("--chunk-size", type=int, default=1200)
    p.add_argument("--chunk-overlap", type=int, default=200)
    return p.parse_args()


def main():
    load_dotenv()
    args = parse_args()

    input_dir = os.path.abspath(args.input_dir)
    if not os.path.isdir(input_dir):
        console.print(f"[red]Error:[/] input_dir not found or not a directory: {input_dir}")
        sys.exit(1)

    console.print(Panel.fit("InsightSphere Ingestion", style="bold cyan"))
    console.print(f"Input: [bold]{input_dir}[/]")
    console.print(f"Persist dir: [bold]{args.persist_dir}[/]")
    console.print(f"Collection: [bold]{args.collection}[/]")
    console.print("\n[bold]Step 1/3:[/] Loading documents...")
    docs = load_documents(input_dir)
    if not docs:
        console.print("[red]No documents matched the supported patterns.[/]")
        sys.exit(1)
    console.print(f"Loaded [bold]{len(docs)}[/] files")

    console.print("\n[bold]Step 2/3:[/] Splitting into chunks...")
    chunks = chunk_documents(docs, args.chunk_size, args.chunk_overlap)
    console.print(f"Created [bold]{len(chunks)}[/] chunks")

    console.print("\n[bold]Step 3/3:[/] Embedding and persisting to Chroma...")
    embeddings = build_embeddings(args.embed_model)
    vs = persist_chunks(chunks, args.persist_dir, args.collection, embeddings)

    console.print(
        Panel.fit(
            f"Successfully ingested!\nDocs: {len(docs)}  Chunks: {len(chunks)}\nPersist: {args.persist_dir}\nCollection: {args.collection}",
            style="green",
        )
    )


if __name__ == "__main__":
    main()
