# Architecture

Springboard AI v0.1.0 uses a Streamlit client, a FastAPI HTTP API, a stateless conversation service, and an asynchronous Ollama provider. Streamlit calls only the backend. The provider owns one reusable HTTPX client, closed by the FastAPI lifespan.

```mermaid
flowchart LR
  UI[Streamlit] --> API[FastAPI]
  API --> SVC[Conversation service]
  SVC --> P[Provider interface]
  P --> O[Ollama HTTP API]
  O --> M[Local model on GPU or CPU]
```

Conversation history lives in Streamlit session state and is sent on each request. No database or persistent memory is used. Streaming forwards Ollama NDJSON chunks as SSE `token`, `done`, and `error` events. Inference defaults to 2048 context tokens and at most 512 generated tokens. Provider exceptions are mapped to HTTP errors before a response starts and SSE errors after streaming begins.

The provider protocol isolates model access. Ollama is the only implementation in v0.1.0. Remote Ollama cloud aliases are excluded so inference stays local, and chat requests must select an installed local model. Liveness does not depend on Ollama.
