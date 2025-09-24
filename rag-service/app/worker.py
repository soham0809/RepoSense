import os
import json
import tempfile
import shutil
import subprocess
from pathlib import Path

import pika
from git import Repo
from rich.console import Console

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

console = Console()
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@rabbitmq:5672/")
CHROMA_DIR = os.getenv("CHROMA_DIR", "/data/chroma")
EMBED_MODEL = os.getenv("EMBED_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

SUPPORTED_GLOBS = [
    "**/*.py","**/*.js","**/*.ts","**/*.jsx","**/*.tsx","**/*.md","**/*.json","**/*.yml","**/*.yaml","**/*.go","**/*.rb","**/*.java","**/*.cs"
]


def chunk_documents(docs, size=1200, overlap=200):
    splitter = RecursiveCharacterTextSplitter(chunk_size=size, chunk_overlap=overlap)
    return splitter.split_documents(docs)


def index_repo(repo_dir: str, collection: str):
    loaders = []
    for pattern in SUPPORTED_GLOBS:
        loaders.append(DirectoryLoader(repo_dir, glob=pattern, loader_cls=TextLoader, loader_kwargs={"autodetect_encoding": True}, recursive=True))
    docs = []
    for l in loaders:
        try:
            docs.extend(l.load())
        except Exception as e:
            console.print(f"[yellow]loader warn:[/] {e}")
    if not docs:
        console.print("[red]no docs loaded[/]")
        return
    chunks = chunk_documents(docs)
    embeddings = HuggingFaceEmbeddings(model_name=EMBED_MODEL)
    vs = Chroma(collection_name=collection, persist_directory=CHROMA_DIR, embedding_function=embeddings)
    batch = 128
    for i in range(0, len(chunks), batch):
        vs.add_documents(chunks[i:i+batch])
        vs.persist()


def handle_job(ch, method, properties, body):
    try:
        job = json.loads(body)
        job_id = job.get("job_id")
        repo_url = job["repo_url"]
        branch = job.get("branch", "main")
        collection = job.get("collection", "insightsphere_codebase")
        console.print(f"[cyan]job[/] {job_id} cloning {repo_url}@{branch}")
        tmpdir = tempfile.mkdtemp(prefix=f"ingest_{job_id}_")
        Repo.clone_from(repo_url, tmpdir, branch=branch)
        index_repo(tmpdir, collection)
        console.print(f"[green]job done[/] {job_id}")
    except Exception as e:
        console.print(f"[red]job error:[/] {e}")
    finally:
        try:
            shutil.rmtree(tmpdir, ignore_errors=True)
        except Exception:
            pass
        ch.basic_ack(delivery_tag=method.delivery_tag)


def main():
    params = pika.URLParameters(RABBITMQ_URL)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()
    channel.queue_declare(queue="ingest_jobs", durable=True)
    console.print("[bold]Worker listening on ingest_jobs[/]")
    channel.basic_qos(prefetch_count=1)
    channel.basic_consume(queue="ingest_jobs", on_message_callback=handle_job)
    channel.start_consuming()

if __name__ == "__main__":
    main()
