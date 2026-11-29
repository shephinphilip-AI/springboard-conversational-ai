# API

Base URL: `http://127.0.0.1:8000`.

## `GET /health`

Backend liveness. Returns application name, version, and healthy status without contacting Ollama.

## `GET /api/v1/health/ollama`

Checks Ollama and returns `status` and `model_count`; returns HTTP 503 if unavailable.

## `GET /api/v1/models`

Returns dynamically discovered local `{name, size}` models and the configured default. Remote Ollama cloud aliases are excluded. Returns HTTP 503 if Ollama is unavailable.

## `POST /api/v1/chat`

Request:

```json
{"model":"qwen2.5:3b","messages":[{"role":"user","content":"Hello"}],"temperature":0.7,"max_tokens":512}
```

Messages accept `system`, `user`, or `assistant`. Content must be nonempty. The response includes the assistant message, inference duration, and token counts when Ollama supplies them. Invalid requests return 422, provider unavailable returns 503, timeout returns 504, and upstream failures return 502.

## `POST /api/v1/chat/stream`

Accepts the same request. `text/event-stream` events contain JSON data:

```text
event: token
data: {"content":"Hello"}

event: done
data: {"done":true}
```

An `error` event is sent for failures after the stream starts. Clients should treat missing `done` as an incomplete response.
