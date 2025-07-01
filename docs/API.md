# API Reference

## Provider Architecture

All providers inherit from `APIProvider` (abstract base, `src/main.py` ~line 285).

```python
class APIProvider:
    def __init__(self, api_key: str)
    def list_models(self) -> List[str]                          # raises NotImplementedError
    def generate(self, messages, model, **kwargs)               # raises NotImplementedError
    def stream_generate(self, messages, model, callback, **kwargs)  # raises NotImplementedError
```

## Provider Classes

### OpenAIProvider

Handles: OpenAI, Mistral, Perplexity, xAI (Grok), DeepSeek. Uses OpenAI-compatible REST API.

```python
class OpenAIProvider(APIProvider):
    def __init__(self, api_key: str, base_url: str = "https://api.openai.com/v1")
    def list_models(self) -> List[str]
    def stream_generate(self, messages: List[Dict], model: str, callback: Callable, **kwargs)
```

Base URLs for non-OpenAI providers:
- Mistral: `https://api.mistral.ai/v1`
- Perplexity: `https://api.perplexity.ai`
- xAI: `https://api.x.ai/v1`
- DeepSeek: `https://api.deepseek.com/v1`

**Provider-specific quirks handled automatically:**
- Perplexity: consecutive same-role messages are merged; system prompt folded into first user message
- xAI: `presence_penalty` and `frequency_penalty` are stripped from kwargs
- Together.ai: only `temperature`, `max_tokens`, `top_p`, `stop` are passed through

### AnthropicProvider

```python
class AnthropicProvider(APIProvider):
    def list_models(self) -> List[str]      # fetches from https://api.anthropic.com/v1/models
    def stream_generate(self, messages, model, callback, **kwargs)
```

Uses `anthropic.Anthropic` client. System messages extracted and passed as `system=` param.
Supported kwargs: `max_tokens` (default 4096), `temperature` (default 0.7).
Strips: `presence_penalty`, `frequency_penalty`, `top_p`.

### GeminiProvider

```python
class GeminiProvider(APIProvider):
    def list_models(self) -> List[str]      # fetches from Google Generative Language API
    def stream_generate(self, messages, model, callback, **kwargs)
```

No system role — system content is prepended to the first user message.
Role mapping: `assistant` -> `model` for Gemini's API format.

### GroqProvider

```python
class GroqProvider(APIProvider):
    def list_models(self) -> List[str]      # fetches from https://api.groq.com/openai/v1/models
    def stream_generate(self, messages, model, callback, **kwargs)
```

Supported kwargs: `temperature`, `max_tokens`, `top_p`.

### LocalProvider (Ollama)

```python
class LocalProvider(APIProvider):
    def __init__(self, api_key: str = "", base_url: str = "http://localhost:11434")
    def list_models(self) -> List[str]      # fetches from /api/tags
    def stream_generate(self, messages, model, callback, **kwargs)
```

Uses Ollama's `/api/generate` endpoint (not `/api/chat`). Messages are serialized to a prompt string.

### OpenRouterProvider

```python
class OpenRouterProvider(APIProvider):
    def list_models(self) -> List[str]      # fetches from https://openrouter.ai/api/v1/models
    def stream_generate(self, messages, model, callback, **kwargs)
```

Adds `HTTP-Referer` and `X-Title` headers per OpenRouter requirements.

## Streaming Callback Protocol

All `stream_generate` implementations call `callback(content: str, done: bool)`:
- `callback(chunk, False)` — called for each streamed token chunk
- `callback(full_response, True)` — called once when stream completes, with full accumulated response

## Provider Registry

```python
PROVIDER_CLASSES = {
    "OpenAI": OpenAIProvider,
    "Anthropic": AnthropicProvider,
    "Google Gemini": GeminiProvider,
    "Groq": GroqProvider,
    "Local (Ollama)": LocalProvider,
    "OpenRouter": OpenRouterProvider,
    "Mistral": OpenAIProvider,      # different base_url
    "Perplexity": OpenAIProvider,   # different base_url
    "xAI": OpenAIProvider,          # different base_url
    "DeepSeek": OpenAIProvider,     # different base_url
}
```

Use `LightChat.get_provider_instance(provider_name, api_key)` to instantiate the right provider with correct base URL.

## Cost Tracking

```python
API_COSTS = {
    "model-id": {"input": float, "output": float},  # cost per 1K tokens
    ...
    "default": {"input": 0.002, "output": 0.002},   # fallback
}
```

Token counting uses `tiktoken`. Cost is calculated per message and accumulated in DB (`messages.cost`, `conversations.total_cost`).

## Database Functions

```python
init_database()                     # creates DB + tables, safe to call repeatedly
load_config() -> dict               # reads ~/.lightchat_config.json
save_config(config_data: dict)      # writes ~/.lightchat_config.json
```

DB path: `~/.lightchat_ultimate/conversations.db`
Config path: `~/.lightchat_config.json`

## CSM Integration (Optional)

```python
class CSMProcessor:
    def __init__(self, model_size="base", use_mps=True, cache_dir=None)
    def initialize(self) -> bool
    def process_audio(self, audio_data) -> CSMResult

@dataclass
class CSMResult:
    text: str
    emotion: Optional[str]          # happy, sad, angry, neutral, surprised, fear, disgust, contempt
    confidence: float
    speaker_id: Optional[int]
    segments: Optional[List[Dict]]
    processing_time: float
    error: Optional[str]
```

CSM models cached at `~/.lightchat/csm_models/`. Requires `requirements_csm.txt`.
