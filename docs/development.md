# Development

Python 3.11 or newer is required. Install Ollama separately from [ollama.com](https://ollama.com/); the application does not install system software.

## Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
ollama pull qwen2.5:3b
ollama pull qwen2.5:0.5b
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

In another terminal:

```powershell
.\.venv\Scripts\python.exe -m streamlit run frontend/app.py --server.address 127.0.0.1
```

## Linux / macOS shell

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
cp .env.example .env
ollama pull qwen2.5:3b
ollama pull qwen2.5:0.5b
.venv/bin/python -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

In another terminal run `.venv/bin/python -m streamlit run frontend/app.py --server.address 127.0.0.1`.

Adjust `OLLAMA_DEFAULT_MODEL` in `.env` if you prefer another installed model. Defaults are localhost only. Test with `python -m pytest -v`, and lint with `python -m ruff check .` / `python -m ruff format --check .`.

To verify acceleration, run `ollama ps` while generating a response and check `nvidia-smi`. In the implementation smoke check, `qwen2.5:3b` reported 100% GPU in `ollama ps`; `nvidia-smi` showed about 2.3 GiB of 4 GiB VRAM in use.
