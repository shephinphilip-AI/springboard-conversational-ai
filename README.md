# Springboard AI

**Version:** 0.1.0 · **Status:** Initial local conversational engine

Springboard AI is a local-first chat app. Streamlit presents the UI, FastAPI provides chat and model APIs, and Ollama runs a locally installed language model. No paid API keys or cloud services are needed.

## Current features

- Multi-turn chat history held in the browser session
- Select an installed Ollama model and adjust system prompt, temperature, and output length
- Streaming responses over server-sent events
- Backend and Ollama health checks, dynamic model discovery, validation, structured application logs
- Mocked tests that do not need Ollama or model downloads

Persistent memory, RAG, tool calling, multiple agents, voice, authentication, and databases are out of scope for v0.1.0.

## Architecture

`Streamlit → FastAPI → Conversation service → provider interface → Ollama → local model`

See [architecture](docs/architecture.md), [API reference](docs/api.md), and [development guide](docs/development.md).

## Requirements and hardware

- Python 3.11+
- Ollama installed and running locally
- 8 GB RAM minimum; 16 GB recommended
- GPU is optional. The development machine has an NVIDIA RTX 3050 Ti with 4 GB VRAM; actual model placement depends on the model and available memory.

Install Ollama from [ollama.com](https://ollama.com/). The default model is `qwen2.5:3b`; `qwen2.5:0.5b` is the lightweight fallback. Install models explicitly:

```powershell
ollama pull qwen2.5:3b
ollama pull qwen2.5:0.5b
ollama list
```

Check GPU use while generating a response:

```powershell
ollama ps
nvidia-smi
```

`ollama ps` indicates CPU/GPU placement; `nvidia-smi` shows GPU memory and utilization. A live `qwen2.5:3b` smoke inference on the development machine reported **100% GPU** in `ollama ps`, with about 2.3 GiB of 4 GiB VRAM used in `nvidia-smi`.

## Setup and run (Windows PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

Open a second terminal:

```powershell
.\.venv\Scripts\python.exe -m streamlit run frontend/app.py --server.address 127.0.0.1
```

See [development](docs/development.md) for Linux commands and development dependencies. The backend and UI bind to localhost by default. Configure settings in `.env`; the complete defaults are in `.env.example`.

## API example

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/api/v1/models
```

```json
{"model":"qwen2.5:3b","messages":[{"role":"user","content":"Hello"}],"temperature":0.7,"max_tokens":512}
```

POST that body to `/api/v1/chat`, or `/api/v1/chat/stream` for SSE. Full contracts are in [docs/api.md](docs/api.md).

## Tests and lint

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
python -m pytest -v
python -m ruff check .
python -m ruff format --check .
```

Tests use mocked Ollama responses. They do not download models or require a live server. Live inference is an optional manual check after Ollama and a model are installed.

## Implementation status and limitations

The backend, provider integration, streaming UI, schemas, configuration, and mock-test suite are implemented. Live inference and GPU placement remain unverified because the Ollama server was unavailable during implementation. Conversation history is limited to 100 messages and is not persisted beyond Streamlit session state. A fallback model is configured, but model switching is explicit; the application does not silently fall back. There is no authentication; keep both services bound to localhost.

## Roadmap

| Version | Scope |
|---|---|
| v0.1.0 | Basic conversational engine with Ollama |
| v0.2.0 | Multi-agent configuration and session management |
| v0.3.0 | Persistent conversational memory |
| v0.4.0 | Knowledge base and document RAG |
| v0.5.0 | Tool calling and external integrations |
| v0.6.0 | Visual conversational workflow builder |
| v0.7.0 | Automated conversation evaluation |
| v0.8.0 | Real-time voice conversations |
| v0.9.0 | Analytics, security and optimization |
| v1.0.0 | Self-hosted conversational AI platform |
