#!/usr/bin/env python
import argparse
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.table import Table

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_openai import ChatOpenAI
from langchain.chains import RetrievalQA

console = Console()

def parse_args():
    p = argparse.ArgumentParser(
        description="InsightSphere CLI: Query a local ChromaDB code index (RAG)"
    )
    p.add_argument(
        "--persist-dir",
        default=str(Path(__file__).parent / "vectorstore"),
        help="Directory where Chroma vector DB is persisted",
    )
    p.add_argument(
        "--collection",
        default="insightsphere_codebase",
        help="Chroma collection name",
    )
    p.add_argument(
        "--embed-model",
        default="sentence-transformers/all-MiniLM-L6-v2",
        help="HuggingFace sentence-transformers model name (must match ingestion)",
    )
    p.add_argument(
        "--model",
        default="gpt-4o-mini",
        help="OpenAI chat model (e.g., gpt-4o-mini, gpt-4o, gpt-3.5-turbo)",
    )
    p.add_argument("--temperature", type=float, default=0.1)
    p.add_argument("--top-k", type=int, default=6, help="Retriever top-k documents")
    return p.parse_args()


def build_retriever(persist_dir: str, collection: str, embed_model: str, top_k: int):
    embeddings = HuggingFaceEmbeddings(model_name=embed_model)
    vs = Chroma(
        collection_name=collection,
        persist_directory=persist_dir,
        embedding_function=embeddings,
    )
    return vs.as_retriever(search_kwargs={"k": top_k})


def build_llm(model: str, temperature: float):
    # Requires OPENAI_API_KEY in env (or configure base URL for compatible servers)
    return ChatOpenAI(model=model, temperature=temperature)


def main():
    load_dotenv()
    args = parse_args()

    # Load API key from file if provided
    if not os.environ.get("OPENAI_API_KEY") and os.environ.get("OPENAI_API_KEY_PATH"):
        try:
            with open(os.environ["OPENAI_API_KEY_PATH"], "r", encoding="utf-8") as f:
                os.environ["OPENAI_API_KEY"] = f.read().strip()
        except Exception as e:
            console.print(f"[yellow]Warning:[/] Failed to read OPENAI_API_KEY_PATH: {e}")

    if not os.environ.get("OPENAI_API_KEY"):
        console.print("[yellow]Warning:[/] OPENAI_API_KEY not found in environment.")

    if not os.path.isdir(args.persist_dir):
        console.print(f"[red]Error:[/] persist dir not found: {args.persist_dir}")
        sys.exit(1)

    console.print(Panel.fit("InsightSphere Query", style="bold cyan"))
    console.print(
        f"Persist dir: [bold]{args.persist_dir}[/]  Collection: [bold]{args.collection}[/]\n"
        f"Embed model: [bold]{args.embed_model}[/]  LLM: [bold]{args.model}[/]  T={args.temperature}"
    )

    try:
        retriever = build_retriever(args.persist_dir, args.collection, args.embed_model, args.top_k)
    except Exception as e:
        console.print(f"[red]Failed to initialize retriever:[/] {e}")
        sys.exit(1)

    try:
        llm = build_llm(args.model, args.temperature)
    except Exception as e:
        console.print(f"[red]Failed to initialize LLM:[/] {e}")
        sys.exit(1)

    chain = RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type="stuff",
        return_source_documents=True,
    )

    console.print("\nType your question about the codebase. Press Ctrl+C or enter an empty line to exit.\n")

    while True:
        try:
            question = Prompt.ask("[bold green]?[/] Question")
        except (KeyboardInterrupt, EOFError):
            console.print("\nExiting.")
            break
        if not question.strip():
            console.print("Goodbye.")
            break

        with console.status("Thinking..."):
            try:
                result = chain.invoke({"query": question})
            except Exception as e:
                console.print(f"[red]Query failed:[/] {e}")
                continue

        answer = result.get("result") or result.get("answer")
        sources = result.get("source_documents", [])

        console.print(Panel.fit(answer or "(no answer)", title="Answer", style="bold white on blue"))

        if sources:
            table = Table(title="Top Context Chunks", show_lines=True)
            table.add_column("#", style="cyan", no_wrap=True)
            table.add_column("Source", style="magenta")
            table.add_column("Preview", style="white")

            for idx, doc in enumerate(sources, 1):
                src = doc.metadata.get("source", "?")
                snippet = (doc.page_content or "").strip().replace("\n", " ")
                if len(snippet) > 200:
                    snippet = snippet[:200] + "..."
                table.add_row(str(idx), str(src), snippet)
            console.print(table)


if __name__ == "__main__":
    main()
