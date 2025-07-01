# Product Requirements Document

## Product

LightCHAT — a fast, minimal AI chat desktop app.

## Problem

Existing AI chat desktop apps are either:
- Web-wrapped Electron apps with 200-500MB downloads and slow startup
- Cloud-only with no local data storage
- Locked to a single AI provider

## Goals

1. **Fast startup** — launch in under a second on typical hardware
2. **Local-first** — all conversation data in SQLite on the user's machine, no cloud sync
3. **Multi-provider** — switch between 10+ AI providers without leaving the app
4. **Zero vendor lock-in** — user owns their data, can export as Markdown/HTML/JSON

## Non-goals

- Mobile app
- Web version
- Real-time collaboration or shared conversations
- Plugin marketplace
- Self-hosted server component

## Target users

- Developers who use multiple AI providers and want one interface
- Power users who want full conversation history with search and export
- Anyone who doesn't want a 300MB Electron download for a text chat app

## Supported providers (v1.0.0)

| Provider | Notes |
|----------|-------|
| OpenAI | GPT-4o, GPT-4, GPT-3.5 family |
| Anthropic | Claude 3.5, Claude 3 family |
| Google Gemini | Gemini 1.5 Pro/Flash, 2.0 Flash |
| Groq | Llama 3.x, Mixtral, Gemma 2 |
| Mistral | mistral-large, medium, small |
| Perplexity | sonar, sonar-pro, sonar-reasoning family |
| xAI | Grok 2, Grok 3, Grok 4 |
| DeepSeek | deepseek-chat, deepseek-coder |
| OpenRouter | Full model catalog via aggregator |
| Local (Ollama) | Any model running locally |

## Core features (v1.0.0)

- Multi-provider switching with live model list from each provider API
- Streaming responses with progressive text rendering
- SQLite conversation history with folders, search, archive, pin
- Real-time token counting and cost tracking (per message and per session)
- Markdown rendering with syntax-highlighted code blocks
- Conversation export: Markdown, HTML, JSON
- Import from JSON and ChatGPT export format
- Conversation templates
- Draft auto-save
- Speech-to-text via Whisper
- Text-to-speech via macOS native, OpenAI TTS, or ElevenLabs
- Optional CSM voice module with emotion detection
- Background image with opacity control
- Adjustable font size
- Collapsible sidebar and settings panel

## UI layout

Three-panel layout:
- Left: conversation list with folders, search, sort controls
- Center: chat area with streaming messages, action buttons per message
- Right: settings panel (provider, model, temperature, max tokens, system prompt)

Dark mode only. CustomTkinter blue theme.

## Data model

- `conversations` — title, model, system prompt, token totals, cost totals, folder, pinned, archived, hidden flags
- `messages` — role, content, timestamp, tokens, cost, parent_message_id for branching, attachments
- `drafts` — one per conversation, auto-saved
- `templates` — reusable system prompts
- `folders` — hierarchical conversation organization
- `attachments` — file metadata and data stored as base64

## Quality requirements

- Cross-platform: Linux, macOS, Windows
- Python 3.11+ only
- Startup time: under 1 second to window visible
- No blocking UI: all API calls in threads
- All DB writes in try/except with no silent data loss
