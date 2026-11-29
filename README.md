# Springboard AI

A local-first conversational AI platform for building, orchestrating, testing, and deploying intelligent agents.

**Status:** Pre-alpha — initial planning and development. The features below are proposed, not implemented.

## Overview

Springboard AI aims to provide a modular, self-hosted foundation for conversational applications. Developers will be able to configure agents, manage conversations and memory, connect knowledge bases, execute tools, and evaluate responses without relying on paid model APIs.

## Goals

- Support local LLM inference through Ollama, with optional additional providers.
- Provide configurable agents and persistent conversation sessions.
- Enable retrieval-augmented generation (RAG), memory, and tool calling.
- Support streaming text and, eventually, real-time voice interaction.
- Make conversations observable, testable, and reproducible.
- Keep components modular and deployable on user-controlled infrastructure.

## Proposed technology stack

| Layer | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, TypeScript |
| Orchestration | LangGraph |
| Local inference | Ollama |
| Persistence | PostgreSQL (SQLite for initial prototype) |
| Embeddings | Sentence Transformers |
| Vector storage | Qdrant |
| Voice | Faster Whisper, Piper |
| Visual workflow editor | React Flow |
| Testing | Pytest, Playwright |
| Deployment | Docker |

## Proposed architecture

```mermaid
flowchart TD
    A[Chat or voice client] --> B[FastAPI gateway]
    B --> C[Conversation orchestrator]
    C --> D[Session and memory store]
    C --> E[Knowledge retrieval]
    C --> F[Tool execution]
    C --> G[Model provider interface]
    G --> H[Ollama]
    G --> I[Optional external providers]
    C --> J[Evaluation and telemetry]
```

## Development roadmap

| Version | Planned scope |
|---|---|
| v0.1.0 | Basic conversational engine with Ollama, streaming, and automated tests |
| v0.2.0 | Configurable agents and session management |
| v0.3.0 | Persistent conversational memory and context management |
| v0.4.0 | Knowledge bases and document RAG |
| v0.5.0 | Tool calling and external integrations |
| v0.6.0 | Visual conversational workflow builder |
| v0.7.0 | Automated conversation evaluation and regression testing |
| v0.8.0 | Real-time voice conversations |
| v0.9.0 | Analytics, security, and performance optimization |
| v1.0.0 | Self-hosted conversational AI platform |

## Initial milestone: v0.1.0

- [ ] Initialize FastAPI application and configuration.
- [ ] Implement an asynchronous Ollama provider.
- [ ] Define message and conversation schemas.
- [ ] Implement chat and streaming endpoints.
- [ ] Add a basic local chat interface.
- [ ] Handle inference errors, timeouts, and cancellation.
- [ ] Add unit and integration tests using a mock model provider.
- [ ] Document installation and local usage.

## Planned repository structure

```text
springboard-conversational-ai/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── conversation/
│   │   ├── providers/
│   │   └── schemas/
│   └── tests/
├── frontend/
├── docs/
├── .github/workflows/
├── .env.example
├── .gitignore
└── README.md
```

## Getting started

The application is not yet runnable. Installation instructions will be added once the first working milestone is available.

For local model development, install [Ollama](https://ollama.com/) and download a lightweight model:

```bash
ollama pull gemma3:1b
ollama run gemma3:1b
```

The default local Ollama endpoint is `http://localhost:11434`. No paid model API key is required for this initial development path.

## Engineering principles

- Local-first inference with optional provider integrations.
- Clear interfaces and independently testable components.
- Streaming, cancellation, and predictable error handling.
- Explicit user control over stored conversation data.
- Least-privilege tool execution and explicit authorization for sensitive actions.
- No secrets, private conversation logs, or third-party proprietary code in the repository.
- Automated regression tests for conversation behavior and provider integrations.

## License

Not yet selected. No open-source license is granted by this README.
