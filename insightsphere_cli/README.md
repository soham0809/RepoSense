# InsightSphere CLI (Phase 1: RAG Prototype)

A minimal, local command-line tool that ingests a code folder into a ChromaDB vector store using sentence-transformer embeddings and answers natural-language questions via a Retrieval-Augmented Generation (RAG) chain with an LLM (OpenAI by default).

## Features
- Ingests common code/text files from a directory
- Chunks with RecursiveCharacterTextSplitter
- Local embeddings via HuggingFace `all-MiniLM-L6-v2`
- Persistent local ChromaDB store
- Interactive Q&A over your codebase with sources

## Requirements
- Python 3.10+
- Internet for first-time model downloads (sentence-transformers) and for OpenAI API calls

## Setup (Windows PowerShell)
```powershell
# 1) Create and activate venv
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2) Install dependencies
pip install --upgrade pip
pip install -r insightsphere_cli/requirements.txt

# 3) Configure environment (copy .env.example)
Copy-Item insightsphere_cli/.env.example insightsphere_cli/.env
# Edit insightsphere_cli/.env and set OPENAI_API_KEY
```

Alternatively, set a file path in `.env`:
```
OPENAI_API_KEY_PATH=C:\path\to\openai.key
```

## Ingest a repository/folder
```powershell
# Example: ingest the current repo root
python insightsphere_cli/ingest.py . `
  --persist-dir insightsphere_cli/vectorstore `
  --collection insightsphere_codebase `
  --embed-model sentence-transformers/all-MiniLM-L6-v2 `
  --chunk-size 1200 `
  --chunk-overlap 200
```
Notes:
- Supported globs include: *.py, *.js, *.ts, *.jsx, *.tsx, *.md, *.json, *.yml, *.yaml, *.go, *.rb, *.java, *.cs
- The vector DB persists under `--persist-dir` so you can query later.

## Query interactively
```powershell
python insightsphere_cli/query.py `
  --persist-dir insightsphere_cli/vectorstore `
  --collection insightsphere_codebase `
  --embed-model sentence-transformers/all-MiniLM-L6-v2 `
  --model gpt-4o-mini `
  --temperature 0.1 `
  --top-k 6
```
Type questions like:
- Where is the authentication logic handled?
- Explain the purpose of file X.
- What third-party APIs are used?

The tool will show an answer and a table of top context chunks with file sources.

## Troubleshooting
- Torch/transformers downloads are slow: first run will download models; subsequent runs are faster.
- OPENAI_API_KEY missing: set it in `insightsphere_cli/.env` or via `OPENAI_API_KEY_PATH`.
- Empty results: ensure you ingested the right folder and that files matched the supported globs.
- Mismatched embeddings: Use the same `--embed-model` for ingest and query.

## Next Steps (beyond Phase 1)
- Add repo cloning and .gitignore-aware filtering
- Add model selection (local LLMs via OpenAI-compatible servers)
- Add caching and deduplication during re-ingest
- Expand file-type coverage and language-aware chunkers
