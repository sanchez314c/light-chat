#!/usr/bin/env python3
"""
LightChat Enhanced - Modern AI Chat Application
Complete version with all requested features and fixes
"""

import customtkinter as ctk
from tkinter import filedialog, messagebox, Menu as tkMenu
import tkinter as tk
import openai
import requests
import os
import json
import sqlite3
import gc
from pathlib import Path
from datetime import datetime
import asyncio
import platform
import pygame
import io
import subprocess
import threading
import traceback
import re
import markdown
from typing import Dict, List, Optional, Tuple, Any
import tiktoken
from pygments import highlight
from pygments.lexers import get_lexer_by_name, guess_lexer
from pygments.formatters import HtmlFormatter
import tempfile
import base64
from urllib.parse import quote
import time
from PIL import Image, ImageTk
import webbrowser

# Optional imports for various providers
try:
    import google.generativeai as genai
except ImportError:
    genai = None

try:
    from groq import Groq
except ImportError:
    Groq = None

try:
    import anthropic
except ImportError:
    anthropic = None

# Configure CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Font settings - LARGER as requested
FONT_FAMILY = "-apple-system" if platform.system() == "Darwin" else "Segoe UI" if platform.system() == "Windows" else "Ubuntu"
FONT_SIZES = {
    "small": 14,
    "normal": 16,
    "medium": 18,
    "large": 20,
    "xlarge": 24
}

# API Cost Rates (per 1K tokens) - Updated pricing
API_COSTS = {
    # OpenAI Models
    "gpt-4": {"input": 0.03, "output": 0.06},
    "gpt-4-32k": {"input": 0.06, "output": 0.12},
    "gpt-4-turbo-preview": {"input": 0.01, "output": 0.03},
    "gpt-4-turbo": {"input": 0.01, "output": 0.03},
    "gpt-4o": {"input": 0.005, "output": 0.015},
    "gpt-4o-mini": {"input": 0.00015, "output": 0.0006},
    "gpt-3.5-turbo": {"input": 0.0005, "output": 0.0015},
    
    # Anthropic Claude Models
    "claude-3-5-sonnet": {"input": 0.003, "output": 0.015},
    "claude-3-5-haiku": {"input": 0.0008, "output": 0.004},
    "claude-3-opus": {"input": 0.015, "output": 0.075},
    "claude-3-sonnet": {"input": 0.003, "output": 0.015},
    "claude-3-haiku": {"input": 0.00025, "output": 0.00125},
    "claude-2.1": {"input": 0.008, "output": 0.024},
    
    # Google Gemini Models
    "gemini-pro": {"input": 0.000125, "output": 0.000375},
    "gemini-1.5-pro": {"input": 0.00125, "output": 0.00375},
    "gemini-1.5-flash": {"input": 0.000075, "output": 0.0003},
    
    # Groq Models
    "llama-3.2-90b": {"input": 0.00090, "output": 0.00090},
    "llama-3.2-70b": {"input": 0.00070, "output": 0.00070},
    "llama-3.1-405b": {"input": 0.003, "output": 0.003},
    "llama-3.1-70b": {"input": 0.00059, "output": 0.00079},
    "llama-3.1-8b": {"input": 0.00005, "output": 0.00008},
    "mixtral-8x7b": {"input": 0.00027, "output": 0.00027},
    "gemma-2-9b": {"input": 0.00020, "output": 0.00020},
    "gemma-2-27b": {"input": 0.00027, "output": 0.00027},
    
    # Mistral Models
    "mistral-large": {"input": 0.002, "output": 0.006},
    "mistral-medium": {"input": 0.0027, "output": 0.0081},
    "mistral-small": {"input": 0.0002, "output": 0.0006},
    
    # DeepSeek
    "deepseek-chat": {"input": 0.00014, "output": 0.00028},
    "deepseek-coder": {"input": 0.00014, "output": 0.00028},
    
    # xAI Grok
    "grok-beta": {"input": 0.005, "output": 0.015},

    # z.ai GLM Models (Coding Plan — subscription, usage included)
    "glm-5.3": {"input": 0.0, "output": 0.0},
    "glm-5.3-flash": {"input": 0.0, "output": 0.0},
    "glm-5.3-flashx": {"input": 0.0, "output": 0.0},
    
    # Together.ai (meta-llama models)
    "meta-llama/llama-3": {"input": 0.0002, "output": 0.0002},
    "meta-llama/llama-2": {"input": 0.0002, "output": 0.0002},
    
    # Default for unknown models
    "default": {"input": 0.002, "output": 0.002},
}

# macOS Native TTS Dependencies
MACOS_TTS_AVAILABLE = False
NSSpeechSynthesizer = None
try:
    from AppKit import NSSpeechSynthesizer
    MACOS_TTS_AVAILABLE = True
except ImportError:
    print("Warning: AppKit not available - macOS TTS will be disabled")
    pass

# Initialize pygame for audio — non-fatal if no audio device available
# (catch broad: missing mixer submodule raises NotImplementedError, not pygame.error)
try:
    pygame.mixer.init()
    MIXER_AVAILABLE = True
except Exception as _pygame_init_err:
    MIXER_AVAILABLE = False
    print(f"Warning: pygame audio unavailable ({_pygame_init_err}). TTS playback disabled.")

# --- Configuration and API Key Management ---
CONFIG_FILE = os.path.expanduser("~/.lightchat_config.json")

def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            print(f"Warning: Could not load config ({e}), using defaults")
    return {
        "theme": "dark",
        "tts_provider": "None",
        "tts_voice": "",
        "elevenlabs_voice_id": "",
        "openai_tts_voice": "alloy",
        "openai_tts_model": "tts-1",
        "default_system_prompt": "You are a helpful AI assistant.",
        "macos_voice": "Alex",
        "auto_play_tts": False,
        "auto_save_draft": True,
        "show_token_usage": True,
        "enable_markdown": True,
        "enable_syntax_highlight": True,
        "enable_latex": True,
        "conversation_templates": [],
        "whisper_model": "base",
        "whisper_language": "en",
        "enable_voice_input": False,
        "background_opacity": 0.0,
        "show_folders": True,
        "show_hidden_chats": True,
        "compact_sidebar": False,
        "sort_by": "date_edited",
        "sort_order": "newest_first",
        "stream_responses": True,
        "font_size": 16,
    }

# z.ai endpoint toggle: "chat" = pay-as-you-go GLM API,
# "coding" = Coding Plan subscription endpoint. Both are OpenAI-compatible.
ZAI_ENDPOINTS = {
    "chat": "https://api.z.ai/api/paas/v4",
    "coding": "https://api.z.ai/api/coding/paas/v4",
}

def get_zai_base_url():
    """Return the active z.ai base URL from config (default: coding)."""
    try:
        with open(CONFIG_FILE, 'r') as f:
            cfg = json.load(f)
        ep = cfg.get("zai_endpoint", "coding")
        return ZAI_ENDPOINTS.get(ep, ZAI_ENDPOINTS["coding"])
    except (OSError, ValueError):
        return ZAI_ENDPOINTS["coding"]

# --- Advanced generation parameters (parity with Open WebUI v0.12.3 AdvancedParams) ---
# Each entry: label, type, default, min/max/step for numeric controls, placeholder for text.
# "null" (None) values are omitted from the API payload, matching Open WebUI behavior.
ADVANCED_PARAM_DEFS = {
    "openai": [
        {"key": "temperature",        "label": "Temperature",       "type": "slider", "min": 0.0, "max": 2.0, "step": 0.05, "default": 0},
        {"key": "top_p",              "label": "Top P",             "type": "slider", "min": 0.0, "max": 1.0, "step": 0.01, "default": 0},
        {"key": "top_k",              "label": "Top K",             "type": "slider", "min": 0.0, "max": 100.0, "step": 1.0, "default": 0},
        {"key": "min_p",              "label": "Min P",             "type": "slider", "min": 0.0, "max": 1.0, "step": 0.01, "default": 0.0},
        {"key": "max_tokens",         "label": "Max Tokens (0 = API default)", "type": "slider", "min": 0.0, "max": 131072.0, "step": 128.0, "default": 0},
        {"key": "presence_penalty",   "label": "Presence Penalty",  "type": "slider", "min": -2.0, "max": 2.0, "step": 0.1, "default": 0.0},
        {"key": "frequency_penalty",  "label": "Frequency Penalty", "type": "slider", "min": -2.0, "max": 2.0, "step": 0.1, "default": 0.0},
        {"key": "repeat_penalty",     "label": "Repeat Penalty",    "type": "slider", "min": 0.0, "max": 2.0, "step": 0.05, "default": 0},
        {"key": "seed",               "label": "Seed",              "type": "entry",  "default": "", "placeholder": "Enter Seed"},
        {"key": "stop",               "label": "Stop Sequence",     "type": "entry",  "default": "", "placeholder": "Enter stop sequence (comma-separated)"},
        {"key": "reasoning_effort",   "label": "Reasoning Effort",  "type": "entry",  "default": "", "placeholder": "e.g. 'low', 'medium', 'high'"},
        {"key": "logit_bias",         "label": "Logit Bias",        "type": "entry",  "default": "", "placeholder": "e.g. {\"50256\": -100}"},
    ],
    "ollama": [
        {"key": "temperature",        "label": "Temperature",       "type": "slider", "min": 0.0, "max": 2.0, "step": 0.05, "default": 0},
        {"key": "top_p",              "label": "Top P",             "type": "slider", "min": 0.0, "max": 1.0, "step": 0.01, "default": 0},
        {"key": "top_k",              "label": "Top K",             "type": "slider", "min": 0.0, "max": 100.0, "step": 1.0, "default": 0},
        {"key": "min_p",              "label": "Min P",             "type": "slider", "min": 0.0, "max": 1.0, "step": 0.01, "default": 0.0},
        {"key": "repeat_penalty",     "label": "Repeat Penalty",    "type": "slider", "min": 0.0, "max": 2.0, "step": 0.05, "default": 0},
        {"key": "num_ctx",            "label": "Context Length (num_ctx, 0 = model default)", "type": "slider", "min": 0.0, "max": 262144.0, "step": 512.0, "default": 0},
        {"key": "num_predict",        "label": "Max Tokens (num_predict, 0 = API default)", "type": "slider", "min": 0.0, "max": 32768.0, "step": 128.0, "default": 0},
        {"key": "repeat_last_n",      "label": "Repeat Last N (0 = default)", "type": "slider", "min": 0.0, "max": 8192.0, "step": 64.0, "default": 0},
        {"key": "num_keep",           "label": "Keep Alive Tokens (num_keep, 0 = default)", "type": "slider", "min": 0.0, "max": 2048.0, "step": 1.0, "default": 0},
        {"key": "seed",               "label": "Seed",              "type": "entry",  "default": "", "placeholder": "Enter Seed"},
        {"key": "stop",               "label": "Stop Sequence",     "type": "entry",  "default": "", "placeholder": "Enter stop sequence (comma-separated)"},
    ],
    "universal": [
        {"key": "temperature",        "label": "Temperature",       "type": "slider", "min": 0.0, "max": 2.0, "step": 0.05, "default": 0},
        {"key": "top_p",              "label": "Top P",             "type": "slider", "min": 0.0, "max": 1.0, "step": 0.01, "default": 0},
        {"key": "top_k",              "label": "Top K",             "type": "slider", "min": 0.0, "max": 100.0, "step": 1.0, "default": 0},
        {"key": "min_p",              "label": "Min P",             "type": "slider", "min": 0.0, "max": 1.0, "step": 0.01, "default": 0.0},
        {"key": "max_tokens",         "label": "Max Tokens (0 = API default)", "type": "slider", "min": 0.0, "max": 131072.0, "step": 128.0, "default": 0},
        {"key": "presence_penalty",   "label": "Presence Penalty",  "type": "slider", "min": -2.0, "max": 2.0, "step": 0.1, "default": 0.0},
        {"key": "frequency_penalty",  "label": "Frequency Penalty", "type": "slider", "min": -2.0, "max": 2.0, "step": 0.1, "default": 0.0},
        {"key": "repeat_penalty",     "label": "Repeat Penalty",    "type": "slider", "min": 0.0, "max": 2.0, "step": 0.05, "default": 0},
        {"key": "seed",               "label": "Seed",              "type": "entry",  "default": "", "placeholder": "Enter Seed"},
        {"key": "stop",               "label": "Stop Sequence",     "type": "entry",  "default": "", "placeholder": "Enter stop sequence (comma-separated)"},
        {"key": "reasoning_effort",   "label": "Reasoning Effort",  "type": "entry",  "default": "", "placeholder": "e.g. 'low', 'medium', 'high'"},
    ],
}

# Provider → which param set applies. z.ai (GLM), OpenAI-compatible providers and
# OpenRouter share the OpenAI schema; Ollama gets the Ollama options schema.
PARAM_SCHEMA_FOR_PROVIDER = {
    "z.ai": "openai",
    "OpenAI": "openai",
    "Mistral": "openai",
    "Perplexity": "openai",
    "xAI": "openai",
    "DeepSeek": "openai",
    "OpenRouter": "openai",
    "Groq": "openai",
    "Local (Ollama)": "ollama",
}

def parse_stop_sequences(raw):
    """'foo,bar' -> ['foo','bar']; empty -> None."""
    if not raw or not raw.strip():
        return None
    parts = [p.strip() for p in raw.split(",")]
    return [p for p in parts if p] or None

def parse_logit_bias(raw):
    """JSON object string -> dict for the API; empty/invalid -> None."""
    if not raw or not raw.strip():
        return None
    try:
        obj = json.loads(raw)
        return obj if isinstance(obj, dict) else None
    except ValueError:
        print(f"Warning: ignoring invalid logit_bias JSON: {raw!r}")
        return None

def parse_seed(raw):
    """Seed string -> int if numeric, else raw (Ollama accepts int); empty -> None."""
    if raw is None or str(raw).strip() == "":
        return None
    s = str(raw).strip()
    try:
        return int(s)
    except ValueError:
        return None

def parse_reasoning_effort(raw):
    if not raw or not str(raw).strip():
        return None
    return str(raw).strip().lower()

def build_generation_params(get_value, provider_name):
    """Collect advanced params into an API-ready dict.

    get_value(key) returns the raw UI string/var value for a param key.
    Returns only non-None values, mapped to each provider's native schema
    (OpenAI-compatible names, or Ollama options names).
    """
    schema = PARAM_SCHEMA_FOR_PROVIDER.get(provider_name, "universal")
    defs = ADVANCED_PARAM_DEFS[schema]
    params = {}
    for d in defs:
        k = d["key"]
        raw = get_value(k)
        if d["type"] == "slider":
            try:
                v = float(raw)
            except (TypeError, ValueError):
                continue
            v = int(v) if float(v).is_integer() and d["max"] > 8 else v
            if v == 0:
                continue  # 0 = "not set" for every slider — bare payload unless the user sets a value
            if k == "max_tokens" and schema == "ollama":
                params["num_predict"] = v
            else:
                params[k] = v
        elif k == "stop":
            v = parse_stop_sequences(raw)
            if v:
                params[k] = v
        elif k == "logit_bias":
            v = parse_logit_bias(raw)
            if v:
                params[k] = v
        elif k == "seed":
            v = parse_seed(raw)
            if v is not None:
                params[k] = v
        elif k == "reasoning_effort":
            v = parse_reasoning_effort(raw)
            if v:
                params[k] = v
    return params

def save_config(config_data):
    # Strip API keys from config before saving to disk — keys live in env vars or are
    # entered at runtime only. Never persist secrets to the JSON file.
    api_key_fields = [
        "openai_api_key", "anthropic_api_key", "openrouter_api_key",
        "elevenlabs_api_key", "google_api_key", "groq_api_key", "zai_api_key",
        "together_api_key", "mistral_api_key", "perplexity_api_key",
        "xai_api_key", "deepseek_api_key", "meta_api_key",
    ]
    safe_data = {k: v for k, v in config_data.items() if k not in api_key_fields}
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(safe_data, f, indent=2)
    except OSError as e:
        print(f"Warning: Could not save config: {e}")

# --- Database Setup ---
DB_DIR = os.path.expanduser("~/.lightchat_ultimate")
DB_PATH = os.path.join(DB_DIR, "conversations.db")

def ensure_db_directory():
    Path(DB_DIR).mkdir(parents=True, exist_ok=True)

def get_db_connection() -> sqlite3.Connection:
    """Return a SQLite connection with foreign keys and WAL mode enabled."""
    ensure_db_directory()
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_database():
    ensure_db_directory()
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        # Enable WAL mode for better concurrent access and crash safety
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA foreign_keys=ON")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_active_at TEXT NOT NULL,
            llm_model TEXT,
            system_prompt TEXT,
            total_tokens INTEGER DEFAULT 0,
            total_cost REAL DEFAULT 0.0,
            tags TEXT,
            archived BOOLEAN DEFAULT 0,
            pinned BOOLEAN DEFAULT 0,
            folder_id INTEGER,
            is_temporary BOOLEAN DEFAULT 0,
            is_hidden BOOLEAN DEFAULT 0
        )""")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            tokens_used INTEGER DEFAULT 0,
            cost REAL DEFAULT 0.0,
            edited BOOLEAN DEFAULT 0,
            parent_message_id INTEGER,
            api_response_json TEXT,
            attachments TEXT,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )""")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS drafts (
            conversation_id INTEGER PRIMARY KEY,
            content TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
        )""")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            prompt TEXT NOT NULL,
            description TEXT,
            created_at TEXT NOT NULL
        )""")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS folders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            parent_id INTEGER,
            created_at TEXT NOT NULL,
            color TEXT
        )""")

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS attachments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            conversation_id INTEGER NOT NULL,
            message_id INTEGER,
            filename TEXT NOT NULL,
            file_type TEXT,
            file_size INTEGER,
            file_data TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
            FOREIGN KEY (message_id) REFERENCES messages(id) ON DELETE CASCADE
        )""")

        # Add any missing columns for schema migrations
        columns_to_add = [
            ("conversations", "total_cost", "REAL DEFAULT 0.0"),
            ("conversations", "pinned", "BOOLEAN DEFAULT 0"),
            ("conversations", "folder_id", "INTEGER"),
            ("conversations", "is_temporary", "BOOLEAN DEFAULT 0"),
            ("conversations", "is_hidden", "BOOLEAN DEFAULT 0"),
            ("messages", "cost", "REAL DEFAULT 0.0"),
            ("messages", "attachments", "TEXT"),
        ]

        for table, column, definition in columns_to_add:
            try:
                cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {definition}")
            except sqlite3.OperationalError:
                # Column already exists — expected on subsequent runs
                pass

        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

# --- API Provider Classes ---
class APIProvider:
    """Base class for API providers"""
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def list_models(self) -> List[str]:
        raise NotImplementedError
    
    def generate(self, messages: List[Dict], model: str, **kwargs):
        raise NotImplementedError
    
    def stream_generate(self, messages: List[Dict], model: str, callback, **kwargs):
        raise NotImplementedError

class OpenAIProvider(APIProvider):
    """OpenAI-compatible API provider (handles OpenAI, Together, Mistral, Perplexity, xAI, DeepSeek)"""
    def __init__(self, api_key: str, base_url: str = None):
        super().__init__(api_key)
        self.base_url = base_url or "https://api.openai.com/v1"
    
    def list_models(self) -> List[str]:
        if not self.api_key:
            return self._get_default_models()
        
        try:
            # Customize endpoint based on provider (from base_url)
            models_endpoint = f"{self.base_url}/models"
            if "together" in self.base_url:
                models_endpoint = "https://api.together.xyz/models"  # No /v1 for Together
            elif "perplexity" in self.base_url:
                models_endpoint = "https://api.perplexity.ai/models"  # Assuming they added it; fallback if not

            headers = {"Authorization": f"Bearer {self.api_key}"}
            response = requests.get(models_endpoint, headers=headers, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Parse models (standard OpenAI format: data['data'] list with 'id')
            models = [m['id'] for m in data.get('data', []) if 'id' in m]
            return sorted(models) if models else self._get_default_models()
        except Exception as e:
            print(f"Error fetching models from {self.base_url}: {e}")
            return self._get_default_models()
    
    def _get_default_models(self):
        """Fallback models based on provider"""
        defaults = {
            "together": ["meta-llama/Meta-Llama-3.1-405B-Instruct-Turbo", "meta-llama/Meta-Llama-3.1-70B-Instruct-Turbo"],
            "mistral": ["mistral-large-latest", "mistral-medium-latest", "mistral-small-latest"],
            "perplexity": ["sonar", "sonar-pro", "sonar-reasoning", "sonar-reasoning-pro", "sonar-deep-research", "r1-1776"],
            "x.ai": ["grok-2-1212", "grok-3", "grok-4-0709"],
            "deepseek": ["deepseek-chat", "deepseek-coder"],
            "z.ai": ["glm-5.3-flash", "glm-5.3-flashx", "glm-5.3"],
            "default": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"]
        }
        for key in defaults:
            if key in self.base_url:
                return defaults[key]
        return defaults["default"]
    
    def stream_generate(self, messages: List[Dict], model: str, callback, **kwargs):
        client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)
        
        # Handle provider-specific requirements
        processed_messages = messages[:]
        clean_kwargs = kwargs.copy()
        
        # Perplexity requires alternating user/assistant messages
        if "perplexity" in self.base_url.lower():
            # Ensure messages alternate properly
            cleaned_messages = []
            last_role = None
            for msg in processed_messages:
                if msg["role"] == "system":
                    # Perplexity may not support system messages well, merge with first user message
                    if cleaned_messages and cleaned_messages[0]["role"] == "user":
                        cleaned_messages[0]["content"] = msg["content"] + "\n\n" + cleaned_messages[0]["content"]
                    else:
                        # Convert system to user if no user message yet
                        cleaned_messages.append({"role": "user", "content": msg["content"]})
                        last_role = "user"
                elif msg["role"] == last_role and last_role in ["user", "assistant"]:
                    # Merge consecutive messages of same role
                    cleaned_messages[-1]["content"] += "\n\n" + msg["content"]
                else:
                    cleaned_messages.append(msg)
                    last_role = msg["role"]
            processed_messages = cleaned_messages
        
        # xAI doesn't support presence_penalty for certain models
        if "x.ai" in self.base_url.lower():
            # Remove unsupported parameters for xAI
            if "presence_penalty" in clean_kwargs:
                del clean_kwargs["presence_penalty"]
            if "frequency_penalty" in clean_kwargs:
                del clean_kwargs["frequency_penalty"]
        
        # Together.ai specific handling
        if "together" in self.base_url.lower():
            # Together supports limited parameters
            supported_params = ["temperature", "max_tokens", "top_p", "stop"]
            clean_kwargs = {k: v for k, v in clean_kwargs.items() if k in supported_params}
        
        # OpenAI SDK rejects provider-specific extras (top_k, min_p, repeat_penalty, ...)
        # at the client level; OpenAI-compatible backends (z.ai, vLLM, OpenRouter) accept
        # them via extra_body. Split accordingly.
        SDK_KNOWN_PARAMS = {
            "temperature", "top_p", "frequency_penalty", "presence_penalty",
            "seed", "stop", "max_tokens", "reasoning_effort", "logit_bias",
        }
        core_kwargs = {k: v for k, v in clean_kwargs.items() if k in SDK_KNOWN_PARAMS}
        extra_body = {k: v for k, v in clean_kwargs.items() if k not in SDK_KNOWN_PARAMS}
        
        try:
            # Try the full parameter set first; if the backend rejects advanced
            # params (strict OpenAI-compatible servers), retry with the classic
            # set so the request still goes through.
            classic_params = {"temperature", "max_tokens", "top_p", "presence_penalty", "frequency_penalty", "stop", "seed"}
            attempts = [
                (core_kwargs, extra_body),
                ({k: v for k, v in core_kwargs.items() if k in classic_params}, {}),
            ]
            stream = None
            last_err = None
            for attempt_kwargs, attempt_extras in attempts:
                try:
                    stream = client.chat.completions.create(
                        model=model,
                        messages=processed_messages,
                        stream=True,
                        extra_body=attempt_extras or None,
                        **attempt_kwargs
                    )
                    dropped = set(clean_kwargs) - set(attempt_kwargs) - set(attempt_extras)
                    if dropped:
                        print(f"Backend rejected advanced params {sorted(dropped)}; retried without them.")
                    break
                except openai.BadRequestError as e:
                    last_err = e
                    continue
            if stream is None:
                raise last_err
            full_response = ""
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    callback(content, False)
            callback(full_response, True)
            return full_response
        except Exception as e:
            # Provide more helpful error messages
            if "x.ai" in self.base_url.lower() and "presencePenalty" in str(e):
                raise Exception("xAI doesn't support presence_penalty. Try setting it to 0 in Advanced Settings.")
            elif "perplexity" in self.base_url.lower() and "alternate" in str(e).lower():
                raise Exception("Perplexity requires alternating user/assistant messages. Try starting a new conversation.")
            else:
                raise e

class AnthropicProvider(APIProvider):
    """Anthropic API provider"""
    def list_models(self) -> List[str]:
        if not self.api_key:
            return self._get_default_models()
        
        try:
            response = requests.get(
                "https://api.anthropic.com/v1/models",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01"
                },
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            models = [m['id'] for m in data.get('data', []) if 'id' in m]
            return sorted(models) if models else self._get_default_models()
        except Exception as e:
            print(f"Error fetching Anthropic models: {e}")
            return self._get_default_models()
    
    def _get_default_models(self):
        return [
            "claude-3-5-sonnet-20241022", "claude-3-5-haiku-20241022", "claude-3-opus-20240229",
            "claude-3-sonnet-20240229", "claude-3-haiku-20240307", "claude-2.1"
        ]
    
    def stream_generate(self, messages: List[Dict], model: str, callback, **kwargs):
        if not anthropic:
            raise Exception("Anthropic library not installed. Run: pip install anthropic")
        
        # Handle version compatibility
        try:
            # Try newer API first
            client = anthropic.Anthropic(api_key=self.api_key)
            system_prompt = next((m['content'] for m in messages if m['role'] == "system"), "")
            claude_messages = [m for m in messages if m['role'] != "system"]
            
            # Remove unsupported parameters for Anthropic
            # max_tokens is REQUIRED by the Anthropic API — only this field keeps a
            # fallback (API constraint, not a harness default).
            clean_kwargs = {
                "max_tokens": kwargs.get("max_tokens") or 4096,
            }
            if kwargs.get("temperature") is not None:
                clean_kwargs["temperature"] = kwargs["temperature"]
            # Anthropic supports top_p, top_k, and stop_sequences
            if kwargs.get("top_p") is not None:
                clean_kwargs["top_p"] = kwargs["top_p"]
            if kwargs.get("top_k"):
                clean_kwargs["top_k"] = int(kwargs["top_k"])
            if kwargs.get("stop"):
                clean_kwargs["stop_sequences"] = kwargs["stop"]
            
            stream = client.messages.create(
                model=model,
                system=system_prompt if system_prompt else None,
                messages=claude_messages,
                stream=True,
                **clean_kwargs
            )
            
            full_response = ""
            for event in stream:
                if hasattr(event, 'type') and event.type == "content_block_delta":
                    content = event.delta.text
                    full_response += content
                    callback(content, False)
                elif hasattr(event, 'delta') and hasattr(event.delta, 'text'):
                    content = event.delta.text
                    full_response += content
                    callback(content, False)
            callback(full_response, True)
            return full_response
        except Exception as e:
            # Fallback for older API version
            raise Exception(f"Anthropic API error: {str(e)}. You may need to update the anthropic library: pip install --upgrade anthropic")

class GeminiProvider(APIProvider):
    """Google Gemini API provider"""
    def list_models(self) -> List[str]:
        if not self.api_key or not genai:
            return self._get_default_models()
        
        try:
            genai.configure(api_key=self.api_key)
            response = requests.get(
                "https://generativelanguage.googleapis.com/v1beta/models",
                params={"key": self.api_key},
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            models = [m['name'].replace("models/", "") for m in data.get('models', []) if 'generateContent' in m.get('supportedGenerationMethods', [])]
            print(f"Gemini API returned {len(models)} models")
            return sorted(models) if models else self._get_default_models()
        except Exception as e:
            print(f"Error fetching Gemini models: {e}")
            return self._get_default_models()
    
    def _get_default_models(self):
        return ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-2.0-flash"]
    
    def stream_generate(self, messages: List[Dict], model: str, callback, **kwargs):
        if not genai:
            raise Exception("Google Generative AI library not installed. Run: pip install google-generativeai")
        genai.configure(api_key=self.api_key)
        gemini_messages = []
        for msg in messages:
            if msg["role"] == "system":
                # Gemini doesn't have a system role, prepend to first user message
                if gemini_messages and gemini_messages[0]["role"] == "user":
                    gemini_messages[0]["parts"][0] = msg["content"] + "\n\n" + gemini_messages[0]["parts"][0]
                else:
                    # If no user message yet, create one with system content
                    gemini_messages.append({"role": "user", "parts": [msg["content"]]})
            elif msg["role"] == "assistant":
                gemini_messages.append({"role": "model", "parts": [msg["content"]]})
            else:  # user
                gemini_messages.append({"role": "user", "parts": [msg["content"]]})
        model_obj = genai.GenerativeModel(model)
        gen_config = {}
        if kwargs.get("temperature") is not None:
            gen_config["temperature"] = kwargs["temperature"]
        if kwargs.get("max_tokens"):
            gen_config["max_output_tokens"] = kwargs["max_tokens"]
        if kwargs.get("top_p") is not None:
            gen_config["top_p"] = kwargs["top_p"]
        if kwargs.get("top_k"):
            gen_config["top_k"] = int(kwargs["top_k"])
        if kwargs.get("stop"):
            gen_config["stop_sequences"] = kwargs["stop"]
        if kwargs.get("seed") is not None:
            gen_config["seed"] = kwargs["seed"]
        response = model_obj.generate_content(gemini_messages, stream=True, generation_config=gen_config)
        full_response = ""
        for chunk in response:
            if chunk.text:
                full_response += chunk.text
                callback(chunk.text, False)
        callback(full_response, True)
        return full_response

class GroqProvider(APIProvider):
    """Groq API provider"""
    def list_models(self) -> List[str]:
        if not self.api_key:
            return self._get_default_models()
        
        try:
            response = requests.get("https://api.groq.com/openai/v1/models", headers={"Authorization": f"Bearer {self.api_key}"}, timeout=10)
            response.raise_for_status()
            data = response.json()
            models = [m['id'] for m in data.get('data', []) if 'id' in m]
            return sorted(models) if models else self._get_default_models()
        except Exception as e:
            print(f"Error fetching Groq models: {e}")
            return self._get_default_models()
    
    def _get_default_models(self):
        return ["llama-3.2-90b-text-preview", "llama-3.2-70b-versatile", "mixtral-8x7b-32768"]
    
    def stream_generate(self, messages: List[Dict], model: str, callback, **kwargs):
        if not Groq:
            raise Exception("Groq library not installed. Run: pip install groq")
        
        try:
            client = Groq(api_key=self.api_key)
            
            # Groq: bare payload — only explicitly set values
            groq_kwargs = {
                "model": model,
                "messages": messages,
                "stream": True,
            }
            if kwargs.get("temperature") is not None:
                groq_kwargs["temperature"] = kwargs["temperature"]
            if kwargs.get("max_tokens"):
                groq_kwargs["max_tokens"] = kwargs["max_tokens"]
            
            # Add optional parameters only if supported
            if "top_p" in kwargs:
                groq_kwargs["top_p"] = kwargs["top_p"]
            for opt in ("stop", "seed", "presence_penalty", "frequency_penalty"):
                if kwargs.get(opt) is not None:
                    groq_kwargs[opt] = kwargs[opt]
            
            stream = client.chat.completions.create(**groq_kwargs)
            full_response = ""
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    callback(content, False)
            callback(full_response, True)
            return full_response
        except Exception as e:
            raise Exception(f"Groq API error: {str(e)}")

class LocalProvider(APIProvider):
    """Local Ollama/Llama.cpp provider"""
    def __init__(self, api_key: str = "", base_url: str = "http://localhost:11434"):
        super().__init__(api_key)
        self.base_url = base_url
    
    def list_models(self) -> List[str]:
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=10)
            response.raise_for_status()
            data = response.json()
            models = [m['name'] for m in data.get('models', [])]
            return sorted(models) if models else self._get_default_models()
        except Exception as e:
            print(f"Error fetching Ollama models: {e}")
            return self._get_default_models()
    
    def _get_default_models(self):
        return ["llama3.2", "llama3.1", "mistral", "codellama", "phi3"]
    
    def stream_generate(self, messages: List[Dict], model: str, callback, **kwargs):
        prompt = ""
        for msg in messages:
            prompt += f"{msg['role'].capitalize()}: {msg['content']}\n\n"
        prompt += "Assistant: "
        options = {}
        if kwargs.get("temperature") is not None:
            options["temperature"] = kwargs["temperature"]
        _np = kwargs.get("num_predict") or kwargs.get("max_tokens")
        if _np:
            options["num_predict"] = _np
        # Pass through Ollama options when provided (Open WebUI-style advanced params)
        for opt in ("top_k", "top_p", "min_p", "repeat_penalty", "repeat_last_n",
                    "num_ctx", "num_keep", "seed", "stop"):
            if kwargs.get(opt) is not None:
                options[opt] = kwargs[opt]
        data = {
            "model": model,
            "prompt": prompt,
            "stream": True,
            "options": options,
        }
        try:
            response = requests.post(
                f"{self.base_url}/api/generate", json=data, stream=True, timeout=120
            )
            response.raise_for_status()
        except requests.exceptions.ConnectionError:
            raise Exception(
                f"Cannot connect to Ollama at {self.base_url}. "
                "Make sure Ollama is running (ollama serve)."
            )
        full_response = ""
        for line in response.iter_lines():
            if line:
                try:
                    chunk = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if "response" in chunk:
                    content = chunk["response"]
                    full_response += content
                    callback(content, False)
        callback(full_response, True)
        return full_response

class OpenRouterProvider(APIProvider):
    """OpenRouter API provider"""
    def list_models(self) -> List[str]:
        if not self.api_key:
            return []
        
        try:
            response = requests.get("https://openrouter.ai/api/v1/models", headers={"Authorization": f"Bearer {self.api_key}"}, timeout=10)
            response.raise_for_status()
            data = response.json()
            models = [m['id'] for m in data.get('data', []) if 'id' in m]
            return sorted(models, key=str.lower) if models else []
        except Exception as e:
            print(f"Error fetching OpenRouter models: {e}")
            return []
    
    def stream_generate(self, messages: List[Dict], model: str, callback, **kwargs):
        client = openai.OpenAI(
            api_key=self.api_key,
            base_url="https://openrouter.ai/api/v1",
            default_headers={
                "HTTP-Referer": "https://github.com/lightchat",
                "X-Title": "LightChat",
            },
        )
        stream = client.chat.completions.create(model=model, messages=messages, stream=True, **kwargs)
        full_response = ""
        for chunk in stream:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                full_response += content
                callback(content, False)
        callback(full_response, True)
        return full_response

class MetaAIProvider(APIProvider):
    """Meta AI provider - Note: Meta models are typically accessed through other providers like Together.ai or Replicate"""
    def __init__(self, api_key: str):
        super().__init__(api_key)
        # Meta doesn't provide a direct API endpoint. Models are available through partners.
        # This is a placeholder implementation
        self.base_url = "https://api.together.xyz"  # Use Together.ai as the backend
    
    def list_models(self) -> List[str]:
        # Return Meta models available through Together.ai
        return self._get_default_models()
    
    def _get_default_models(self):
        return [
            "meta-llama/Llama-3.3-70B-Instruct", 
            "meta-llama/Llama-3.2-90B-Vision-Instruct",
            "meta-llama/Llama-3.1-405B-Instruct", 
            "meta-llama/Llama-3.1-70B-Instruct",
            "meta-llama/Llama-3.1-8B-Instruct",
            "meta-llama/CodeLlama-70B-Instruct"
        ]
    
    def stream_generate(self, messages: List[Dict], model: str, callback, **kwargs):
        # Use Together.ai API to access Meta models
        if not self.api_key:
            raise Exception("API key required. Get one from Together.ai to use Meta models.")
        
        try:
            client = openai.OpenAI(api_key=self.api_key, base_url=self.base_url)
            
            # Filter kwargs for Together.ai compatibility (bare payload)
            together_kwargs = {
                "model": model,
                "messages": messages,
                "stream": True,
            }
            if kwargs.get("temperature") is not None:
                together_kwargs["temperature"] = kwargs["temperature"]
            if kwargs.get("max_tokens"):
                together_kwargs["max_tokens"] = kwargs["max_tokens"]
            
            if "top_p" in kwargs:
                together_kwargs["top_p"] = kwargs["top_p"]
            
            stream = client.chat.completions.create(**together_kwargs)
            full_response = ""
            for chunk in stream:
                if chunk.choices[0].delta.content:
                    content = chunk.choices[0].delta.content
                    full_response += content
                    callback(content, False)
            callback(full_response, True)
            return full_response
        except Exception as e:
            raise Exception(f"Meta AI (via Together.ai) error: {str(e)}. Make sure you're using a Together.ai API key.")
# Provider mappings
PROVIDER_CLASSES = {
    "OpenAI": OpenAIProvider,
    "Anthropic": AnthropicProvider,
    "Google Gemini": GeminiProvider,
    "Groq": GroqProvider,
    "Local (Ollama)": LocalProvider,
    "OpenRouter": OpenRouterProvider,
    # "Together.ai": OpenAIProvider,  # Commented out - not working
    "Mistral": OpenAIProvider,      # Will be handled specially
    "Perplexity": OpenAIProvider,   # Will be handled specially
    "xAI": OpenAIProvider,          # Will be handled specially
    "DeepSeek": OpenAIProvider,     # Will be handled specially
    "z.ai": OpenAIProvider,         # Will be handled specially (base_url in get_provider_instance)
    "vLLM (local)": OpenAIProvider, # Local vLLM server on 127.0.0.1:8080 (base_url in get_provider_instance)
    # "Meta AI": MetaAIProvider,      # Commented out - not working
}

# --- Main Application ---
class LightChat(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Load configuration FIRST
        self.config = load_config()
        
        # Initialize UI
        self.title("LightCHAT")
        self.geometry("1600x900")
        self.minsize(1200, 700)
        
        # Initialize variables
        self.setup_variables()

        # Initialize database schema before any UI loads data from it
        init_database()

        # Create UI
        self.create_menu()
        self.create_ui()
        self.setup_keyboard_shortcuts()
        
        # Initialize data
        init_database()
        self.load_conversations()
        
        # Load models after UI is created
        self.after(1000, self.load_models)
        
        # Setup async event loop for TTS
        self.loop = asyncio.new_event_loop()
        self.async_thread = threading.Thread(target=self._run_async_loop, daemon=True)
        self.async_thread.start()
        
        # Setup window resize handler
        self.bind("<Configure>", self._on_window_resize)
        self._resize_timer = None
        
        # Initialize Whisper if enabled
        if self.config.get("enable_voice_input", False):
            self.init_whisper()
        
        # Window close handler
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Start with a new conversation if none exist
        if not self.conversations:
            self.create_new_conversation()
        
        # Start with right panel visible
        self.right_panel_visible.set(True)
        
        # Load background image if available
        self.load_background_image()
    
    def setup_variables(self):
        """Initialize all application variables"""
        self.conversations = []
        self.current_conversation_id = None
        self.conversation_messages = []
        self.is_generating = False
        self.current_response_label = None
        self.message_widgets = []
        self.draft_save_job = None
        self.draft_save_timer = None
        self.clear_highlight_timer = None
        self.total_session_cost = 0.0
        self.conversation_start_times = {}
        self.background_image = None
        self.background_label = None
        self.rate_limit_tracker = {}
        self.rate_limits = {
            "OpenAI": {"requests": 60, "window": 60},  # 60 requests per minute
            "Anthropic": {"requests": 50, "window": 60},
            "Google Gemini": {"requests": 60, "window": 60},
            "Groq": {"requests": 30, "window": 60},
        }
        
        # Providers
        self.providers = {}
        
        # Model management
        self.available_models = {}
        self.selected_model = tk.StringVar(value="gpt-4o")
        
        # Provider selection
        self.provider_var = tk.StringVar(value=self.config.get("provider", "z.ai"))
        
        # Chat settings (0 = not set — bare payload unless the user sets a value)
        self.temperature = tk.DoubleVar(value=0)
        self.max_tokens = tk.IntVar(value=0)
        self.presence_penalty = tk.DoubleVar(value=0.0)
        self.frequency_penalty = tk.DoubleVar(value=0.0)
        self.top_p = tk.DoubleVar(value=0)
        
        # Advanced generation parameters (Open WebUI-style Advanced Params).
        # Values live in self.advanced_params[key]; the legacy vars above stay
        # wired to the same keys so existing sliders and code keep working.
        self.advanced_params = {}
        saved_params = self.config.get("advanced_params", {})
        if self.config.get("advanced_params_version") != 2:
            # One-time migration: values saved by builds that injected harness
            # defaults (0.7/1.0/2048) are stale, not user-set — start bare.
            saved_params = {}
        self._param_schema = PARAM_SCHEMA_FOR_PROVIDER.get(self.provider_var.get(), "universal")
        _legacy_map = {
            "temperature": self.temperature,
            "top_p": self.top_p,
            "max_tokens": self.max_tokens,
            "presence_penalty": self.presence_penalty,
            "frequency_penalty": self.frequency_penalty,
        }
        for _d in ADVANCED_PARAM_DEFS[self._param_schema]:
            _k = _d["key"]
            if _k in _legacy_map:
                self.advanced_params[_k] = _legacy_map[_k]
                continue
            _val = saved_params.get(self._param_schema, {}).get(_k, saved_params.get(_k, _d["default"]))
            if _d["type"] == "slider":
                self.advanced_params[_k] = tk.DoubleVar(value=float(_val))
            else:
                self.advanced_params[_k] = tk.StringVar(value="" if _val is None else str(_val))
        for _k, _var in _legacy_map.items():
            _val = saved_params.get(self._param_schema, {}).get(_k, saved_params.get(_k))
            if _val is not None:
                try:
                    if isinstance(_var, tk.IntVar):
                        _var.set(int(float(_val)))
                    else:
                        _var.set(float(_val))
                except (ValueError, tk.TclError, TypeError):
                    pass
        
        # UI settings
        self.settings_visible = tk.BooleanVar(value=True)
        self.markdown_enabled = tk.BooleanVar(value=self.config.get("enable_markdown", True))
        self.syntax_highlight_enabled = tk.BooleanVar(value=self.config.get("enable_syntax_highlight", True))
        self.latex_enabled = tk.BooleanVar(value=self.config.get("enable_latex", True))
        self.auto_play_tts = tk.BooleanVar(value=self.config.get("auto_play_tts", False))
        self.show_token_usage = tk.BooleanVar(value=self.config.get("show_token_usage", True))
        self.stream_responses = tk.BooleanVar(value=self.config.get("stream_responses", True))
        
        # Current folder filter for conversations
        self.current_folder_filter = None
        
        # Panel visibility states
        self.left_panel_visible = tk.BooleanVar(value=True)
        self.right_panel_visible = tk.BooleanVar(value=True)
        
        # View settings
        self.show_folders = tk.BooleanVar(value=self.config.get("show_folders", True))
        self.show_hidden_chats = tk.BooleanVar(value=self.config.get("show_hidden_chats", True))
        self.compact_sidebar = tk.BooleanVar(value=self.config.get("compact_sidebar", False))
        self.status_bar_visible = tk.BooleanVar(value=True)
        
        # Sort settings
        self.sort_by = tk.StringVar(value=self.config.get("sort_by", "date_edited"))
        self.sort_order = tk.StringVar(value=self.config.get("sort_order", "newest_first"))
        
        # Background opacity
        self.background_opacity = tk.DoubleVar(value=self.config.get("background_opacity", 0.0))
        
        # TTS settings
        self.tts_provider = tk.StringVar(value=self.config.get("tts_provider", "None"))
        self.tts_voices = {}
        self.macos_voice = tk.StringVar(value=self.config.get("macos_voice", "Alex"))
        self.elevenlabs_voice = tk.StringVar(value=self.config.get("elevenlabs_voice_id", ""))
        self.openai_tts_voice = tk.StringVar(value=self.config.get("openai_tts_voice", "alloy"))
        self.openai_tts_model = tk.StringVar(value=self.config.get("openai_tts_model", "tts-1"))
        
        # Whisper settings
        self.whisper_model = tk.StringVar(value=self.config.get("whisper_model", "base"))
        self.whisper_language = tk.StringVar(value=self.config.get("whisper_language", "en"))
        self.enable_voice_input = tk.BooleanVar(value=self.config.get("enable_voice_input", False))
        self.is_recording = False
        self.whisper = None
        
        # API Keys (loaded from environment or config)
        self.api_keys = {
            "openai": os.getenv("OPENAI_API_KEY", self.config.get("openai_api_key", "")),
            "anthropic": os.getenv("ANTHROPIC_API_KEY", self.config.get("anthropic_api_key", "")),
            "openrouter": os.getenv("OPENROUTER_API_KEY", self.config.get("openrouter_api_key", "")),
            "elevenlabs": os.getenv("ELEVENLABS_API_KEY", self.config.get("elevenlabs_api_key", "")),
            "google": os.getenv("GEMINI_API_KEY", os.getenv("GOOGLE_API_KEY", self.config.get("google_api_key", ""))),
            "groq": os.getenv("GROQ_API_KEY", self.config.get("groq_api_key", "")),
            "zai": os.getenv("ZAI_API_KEY", self.config.get("zai_api_key", "")),
            "together": os.getenv("TOGETHER_API_KEY", self.config.get("together_api_key", "")),
            "mistral": os.getenv("MISTRAL_API_KEY", self.config.get("mistral_api_key", "")),
            "perplexity": os.getenv("PERPLEXITY_API_KEY", self.config.get("perplexity_api_key", "")),
            "xai": os.getenv("XAI_API_KEY", self.config.get("xai_api_key", "")),
            "deepseek": os.getenv("DEEPSEEK_API_KEY", self.config.get("deepseek_api_key", "")),
            "meta": os.getenv("META_AI_API_KEY", os.getenv("META_API_KEY", self.config.get("meta_api_key", ""))),
        }
        
        # Local settings
        self.local_base_url = tk.StringVar(value=self.config.get("local_base_url", "http://localhost:11434"))
        
        # z.ai endpoint: "chat" (pay-as-you-go GLM API) or "coding" (Coding Plan)
        self.zai_endpoint_var = tk.StringVar(value=self.config.get("zai_endpoint", "coding"))
        
        # Default model: GLM on the Coding Plan (subscription-included)
        default_model = self.config.get("model") or "glm-5.3-flash"
        self.selected_model = tk.StringVar(value=default_model)
    
    def create_menu(self):
        """Create application menu bar"""
        menubar = tkMenu(self)
        self.configure(menu=menubar)
        
        # File menu
        file_menu = tkMenu(menubar, tearoff=0)
        file_menu.add_command(label="New Chat", command=self.create_new_conversation, accelerator="⌘N")
        file_menu.add_command(label="New Temporary Chat", command=self.create_temporary_conversation)
        file_menu.add_command(label="New Folder...", command=self.create_folder, accelerator="⇧⌘N")
        file_menu.add_separator()
        file_menu.add_command(label="Close", command=self.close_window, accelerator="⌘W")
        file_menu.add_separator()
        import_menu = tkMenu(file_menu, tearoff=0)
        import_menu.add_command(label="From JSON...", command=self.import_conversations)
        import_menu.add_command(label="From ChatGPT Export...", command=self.import_chatgpt)
        file_menu.add_cascade(label="Import", menu=import_menu)
        file_menu.add_command(label="Export...", command=self.show_export_menu)
        menubar.add_cascade(label="File", menu=file_menu)
        
        # Edit menu
        edit_menu = tkMenu(menubar, tearoff=0)
        edit_menu.add_command(label="Undo", state="disabled", accelerator="⌘Z")
        edit_menu.add_command(label="Redo", state="disabled", accelerator="⇧⌘Z")
        edit_menu.add_separator()
        edit_menu.add_command(label="Cut", accelerator="⌘X")
        edit_menu.add_command(label="Copy", command=self.copy_selection, accelerator="⌘C")
        edit_menu.add_command(label="Paste", accelerator="⌘V")
        edit_menu.add_command(label="Delete")
        edit_menu.add_command(label="Select All", accelerator="⌘A")
        edit_menu.add_separator()
        edit_menu.add_command(label="Regenerate Response", command=self.regenerate_last_message, accelerator="⌘R")
        edit_menu.add_command(label="Copy Last Response", command=self.copy_last_response, accelerator="⇧⌘C")
        edit_menu.add_command(label="Copy & Close", command=self.copy_and_close, accelerator="⇧⌘X")
        edit_menu.add_command(label="Edit Last Message...", command=self.edit_last_message, accelerator="⌘E")
        edit_menu.add_separator()
        edit_menu.add_command(label="Find...", command=self.search_in_chat, accelerator="⌘F")
        edit_menu.add_command(label="Find in Workspace...", command=self.search_all_chats, accelerator="⇧⌘F")
        edit_menu.add_separator()
        edit_menu.add_command(label="AutoFill", state="disabled")
        edit_menu.add_command(label="Emoji & Symbols", command=self.show_emoji_picker, accelerator="fn E")
        menubar.add_cascade(label="Edit", menu=edit_menu)
        
        # View menu
        view_menu = tkMenu(menubar, tearoff=0)
        view_menu.add_checkbutton(label="Markdown & Code Syntax", variable=self.markdown_enabled)
        view_menu.add_checkbutton(label="LaTeX & Math Expressions", variable=self.latex_enabled)
        view_menu.add_separator()
        sort_menu = tkMenu(view_menu, tearoff=0)
        sort_menu.add_radiobutton(label="Date Edited", variable=self.sort_by, value="date_edited", command=self.update_sort)
        sort_menu.add_radiobutton(label="Date Created", variable=self.sort_by, value="date_created", command=self.update_sort)
        sort_menu.add_radiobutton(label="Title", variable=self.sort_by, value="title", command=self.update_sort)
        sort_menu.add_separator()
        sort_menu.add_radiobutton(label="Newest First", variable=self.sort_order, value="newest_first", command=self.update_sort)
        sort_menu.add_radiobutton(label="Oldest First", variable=self.sort_order, value="oldest_first", command=self.update_sort)
        view_menu.add_cascade(label="Sort Chats By", menu=sort_menu)
        view_menu.add_separator()
        view_menu.add_checkbutton(label="Compact Sidebar", variable=self.compact_sidebar, command=self.toggle_compact_sidebar)
        view_menu.add_checkbutton(label="Show Folders", variable=self.show_folders, command=self.toggle_folders)
        view_menu.add_checkbutton(label="Hidden Chats", variable=self.show_hidden_chats, command=self.toggle_hidden_chats)
        view_menu.add_separator()
        view_menu.add_checkbutton(label="Status Bar", variable=self.status_bar_visible, command=self.toggle_status_bar, accelerator="⌘/")
        view_menu.add_separator()
        view_menu.add_command(label="Increase Font Size", command=self.increase_font_size, accelerator="⌘+")
        view_menu.add_command(label="Reset Font Size", command=self.reset_font_size, accelerator="⌘0")
        view_menu.add_command(label="Decrease Font Size", command=self.decrease_font_size, accelerator="⌘-")
        view_menu.add_separator()
        view_menu.add_command(label="Active Chats", command=lambda: self.show_chat_view("active"), accelerator="⇧⌘1")
        view_menu.add_command(label="Favorite Chats", command=lambda: self.show_chat_view("favorites"), accelerator="⇧⌘2")
        view_menu.add_command(label="Inline Chats", command=lambda: self.show_chat_view("inline"), accelerator="⇧⌘3")
        view_menu.add_command(label="Archived Chats", command=lambda: self.show_chat_view("archived"), accelerator="⇧⌘0")
        view_menu.add_separator()
        view_menu.add_command(label="Hide Sidebar", command=self.toggle_left_panel, accelerator="⌘S")
        view_menu.add_command(label="Enter Full Screen", command=self.toggle_full_screen, accelerator="fn F")
        menubar.add_cascade(label="View", menu=view_menu)
        
        # Conversation menu
        conv_menu = tkMenu(menubar, tearoff=0)
        export_submenu = tkMenu(conv_menu, tearoff=0)
        export_submenu.add_command(label="Export as Markdown", command=lambda: self.export_conversation("markdown"))
        export_submenu.add_command(label="Export as HTML", command=lambda: self.export_conversation("html"))
        export_submenu.add_command(label="Export as JSON", command=lambda: self.export_conversation("json"))
        conv_menu.add_cascade(label="Export", menu=export_submenu)
        conv_menu.add_separator()
        conv_menu.add_command(label="Reset Context", command=self.reset_context, accelerator="⇧⌘K")
        conv_menu.add_command(label="Clear Context Marker", command=self.clear_context_marker)
        conv_menu.add_separator()
        conv_menu.add_command(label="Select Next Conversation", command=self.select_next_conversation, accelerator="⇧⌘]")
        conv_menu.add_command(label="Select Previous Conversation", command=self.select_previous_conversation, accelerator="⇧⌘[")
        conv_menu.add_separator()
        conv_menu.add_command(label="Delete All Messages...", command=self.delete_all_messages, accelerator="`⇧⌘K")
        conv_menu.add_command(label="Delete Conversation...", command=self.delete_current_conversation, accelerator="⇧⌘⌫")
        menubar.add_cascade(label="Conversation", menu=conv_menu)
        
        # Window menu
        window_menu = tkMenu(menubar, tearoff=0)
        window_menu.add_command(label="Minimize", command=self.iconify, accelerator="⌘M")
        window_menu.add_command(label="Zoom", command=self.toggle_zoom)
        menubar.add_cascade(label="Window", menu=window_menu)
        
        # Help menu
        help_menu = tkMenu(menubar, tearoff=0)
        help_menu.add_command(label="About LightCHAT", command=self._show_about)
        help_menu.add_command(label="Keyboard Shortcuts", command=self.show_shortcuts_help)
        help_menu.add_separator()
        help_menu.add_command(label="API Keys...", command=self.configure_api_keys)
        help_menu.add_command(label="TTS Settings...", command=self.configure_tts)
        help_menu.add_command(label="Voice Input Settings...", command=self.configure_voice_input)
        help_menu.add_command(label="Conversation Templates...", command=self.manage_templates)
        menubar.add_cascade(label="Help", menu=help_menu)
    
    def create_ui(self):
        """Create the main UI layout"""
        # Configure grid weights
        self.grid_columnconfigure(0, weight=1, minsize=240)  # Left panel
        self.grid_columnconfigure(1, weight=4)  # Center
        self.grid_columnconfigure(2, weight=1, minsize=300)  # Right panel
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)
        
        # Create panels
        self.create_conversations_panel()
        self.create_chat_panel()
        self.create_settings_panel()
        self.create_status_bar()
    
    def create_conversations_panel(self):
        """Create the conversations list panel"""
        # Container with toggle
        self.left_container = ctk.CTkFrame(self, fg_color="transparent")
        self.left_container.grid(row=0, column=0, sticky="nsew", padx=(10, 5), pady=10)
        
        # Configure grid for toggle button and panel
        self.left_container.grid_columnconfigure(0, weight=1)
        self.left_container.grid_columnconfigure(1, weight=0)
        self.left_container.grid_rowconfigure(0, weight=1)
        
        # Main panel
        self.conversations_panel = ctk.CTkFrame(self.left_container, corner_radius=15)
        self.conversations_panel.grid(row=0, column=0, sticky="nsew")
        
        # Toggle button
        self.left_toggle_btn = ctk.CTkButton(
            self.left_container, 
            text="◁", 
            width=20,
            height=40,
            font=("", 16),
            fg_color="transparent",
            hover_color=("gray80", "gray20"),
            command=self.toggle_left_panel
        )
        self.left_toggle_btn.grid(row=0, column=1, sticky="ns", padx=(5, 0))
        
        # Header
        header = ctk.CTkFrame(self.conversations_panel, fg_color="transparent")
        header.pack(fill="x", padx=20, pady=(5, 5))
        
        ctk.CTkLabel(
            header, 
            text="Conversations", 
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(side="left")
        
        ctk.CTkButton(
            header,
            text="+ New Chat",
            width=100,
            height=32,
            corner_radius=8,
            command=self.create_new_conversation
        ).pack(side="right")
        
        # Search
        search_frame = ctk.CTkFrame(self.conversations_panel, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(0, 10))
        
        # Search icon
        search_icon = ctk.CTkLabel(search_frame, text="🔍", font=("", 16))
        search_icon.pack(side="left", padx=(5, 0))
        
        # Search entry
        self.search_var = tk.StringVar()
        self.search_entry = ctk.CTkEntry(
            search_frame,
            placeholder_text="Search",
            textvariable=self.search_var,
            corner_radius=10
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(5, 0))
        self.search_var.trace("w", self._on_search_changed)
        
        # Folders section
        self.folders_frame = ctk.CTkFrame(self.conversations_panel, fg_color="transparent")
        self.folders_frame.pack(fill="x", padx=20, pady=(10, 0))
        
        # Conversations list (scrollable)
        self.conversations_list = ctk.CTkScrollableFrame(
            self.conversations_panel,
            corner_radius=0,
            fg_color="transparent"
        )
        self.conversations_list.pack(fill="both", expand=True, padx=10)
        
        # Load folders
        self.load_folders()
        
        # Bottom buttons
        btn_frame = ctk.CTkFrame(self.conversations_panel, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(10, 20))
        
        ctk.CTkButton(
            btn_frame,
            text="Export All",
            width=90,
            height=28,
            corner_radius=6,
            command=self.export_all_conversations
        ).pack(side="left", padx=(0, 5))
        
        ctk.CTkButton(
            btn_frame,
            text="Import",
            width=90,
            height=28,
            corner_radius=6,
            command=self.import_conversations
        ).pack(side="left")
    
    def create_chat_panel(self):
        """Create the main chat interface"""
        panel = ctk.CTkFrame(self, fg_color="transparent")
        panel.grid(row=0, column=1, sticky="nsew", padx=5, pady=10)
        panel.grid_rowconfigure(1, weight=1)
        panel.grid_columnconfigure(0, weight=1)
        
        # Header
        header = ctk.CTkFrame(panel, fg_color="transparent", height=60)
        header.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        header.grid_columnconfigure(0, weight=1)
        
        self.chat_title = ctk.CTkLabel(
            header,
            text="New Conversation",
            font=ctk.CTkFont(size=FONT_SIZES["xlarge"], weight="bold")
        )
        self.chat_title.grid(row=0, column=0, sticky="w", padx=20)
        
        # Token info label
        self.info_label = ctk.CTkLabel(
            header,
            text="0 tokens • $0.0000",
            font=ctk.CTkFont(size=FONT_SIZES["normal"]),
            text_color=("gray60", "gray40")
        )
        self.info_label.grid(row=0, column=1, sticky="e", padx=20)
        
        # Messages area container for background (Gemini-style light background)
        messages_container = ctk.CTkFrame(panel, corner_radius=15, fg_color=("#F8F9FA", "gray15"))
        messages_container.grid(row=1, column=0, sticky="nsew", padx=20)
        messages_container.grid_rowconfigure(0, weight=1)
        messages_container.grid_columnconfigure(0, weight=1)
        
        # Messages area (scrollable)
        self.messages_frame = ctk.CTkScrollableFrame(
            messages_container,
            corner_radius=0,
            fg_color="transparent"
        )
        self.messages_frame.grid(row=0, column=0, sticky="nsew")
        
        # Input area
        self.create_input_area(panel)
    
    def create_input_area(self, parent):
        """Create Gemini-style input area"""
        input_container = ctk.CTkFrame(parent, fg_color="transparent")
        input_container.grid(row=2, column=0, sticky="ew", padx=20, pady=(10, 0))
        input_container.grid_columnconfigure(0, weight=1)
        
        # Attachments display
        self.attachments_frame = ctk.CTkFrame(input_container, fg_color="transparent", height=40)
        self.attachments_frame.grid(row=0, column=0, sticky="ew", pady=(0, 5))
        self.attachments_frame.grid_columnconfigure(0, weight=1)
        self.attached_files = []
        
        # Button row for attachment and input
        button_row = ctk.CTkFrame(input_container, fg_color="transparent")
        button_row.grid(row=1, column=0, sticky="ew")
        button_row.grid_columnconfigure(1, weight=1)
        
        # Attachment button on the left, outside
        self.attach_btn = ctk.CTkButton(
            button_row,
            text="📎",
            width=40,
            height=40,
            corner_radius=20,
            fg_color="transparent",
            hover_color=("gray80", "gray30"),
            font=("", 20),
            command=self.attach_file
        )
        self.attach_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Input background - rounded frame
        input_bg = ctk.CTkFrame(button_row, corner_radius=25, height=60)
        input_bg.grid(row=0, column=1, sticky="ew")
        input_bg.grid_columnconfigure(0, weight=1)
        
        # Microphone button on the right, outside
        self.mic_btn = ctk.CTkButton(
            button_row,
            text="🎤",
            width=40,
            height=40,
            corner_radius=20,
            fg_color="transparent",
            hover_color=("gray80", "gray30"),
            font=("", 20),
            command=self.toggle_voice_recording
        )
        self.mic_btn.grid(row=0, column=2, padx=(10, 0))
        
        # Text input
        self.message_input = ctk.CTkTextbox(
            input_bg,
            height=40,
            wrap="word",
            font=ctk.CTkFont(size=FONT_SIZES["medium"]),
            fg_color="transparent",
            border_width=0,
            activate_scrollbars=False
        )
        self.message_input.grid(row=0, column=0, sticky="ew", pady=10, padx=(10, 0))
        
        # Configure cursor
        self.message_input._textbox.configure(
            insertwidth=3,
            insertbackground="#007AFF",
            insertofftime=500,
            insertontime=500
        )
        
        # Input counter
        self.input_counter = ctk.CTkLabel(
            input_bg,
            text="0 chars | ~0 tokens • $0.0000",
            font=ctk.CTkFont(size=FONT_SIZES["small"]),
            text_color=("gray60", "gray40")
        )
        self.input_counter.grid(row=1, column=0, sticky="w", padx=(15, 5), pady=(0, 5))
        
        # Bindings
        self.message_input.bind("<Return>", self.send_message)
        self.message_input.bind("<KeyRelease>", self.update_input_counter, add="+")
        self.message_input.bind("<Shift-Return>", lambda e: None)
        self.message_input.bind("<KeyRelease>", lambda e: (self.update_input_height(), self.schedule_draft_save()))
        
        # Send button - INSIDE the input box
        self.send_button = ctk.CTkButton(
            input_bg,
            text="▶",
            width=40,
            height=40,
            corner_radius=20,
            font=("", 20),
            command=self.send_message
        )
        self.send_button.grid(row=0, column=1, padx=(5, 15), pady=10)
        
        # Stop button (hidden by default)
        self.stop_button = ctk.CTkButton(
            input_bg,
            text="◼",
            width=40,
            height=40,
            corner_radius=20,
            fg_color="#FF4444",
            hover_color="#FF0000",
            font=("", 20),
            command=self.stop_generation
        )
        
        
        # Focus on input
        self.message_input.focus_set()
    
    def create_settings_panel(self):
        """Create collapsible settings panel"""
        # Container with toggle
        self.right_container = ctk.CTkFrame(self, fg_color="transparent")
        self.right_container.grid(row=0, column=2, sticky="nsew", padx=(5, 10), pady=10)
        
        # Configure grid for toggle button and panel
        self.right_container.grid_columnconfigure(0, weight=0)
        self.right_container.grid_columnconfigure(1, weight=1)
        self.right_container.grid_rowconfigure(0, weight=1)
        
        # Toggle button
        self.right_toggle_btn = ctk.CTkButton(
            self.right_container,
            text="▷",
            width=20,
            height=40,
            font=("", 16),
            fg_color="transparent",
            hover_color=("gray80", "gray20"),
            command=self.toggle_right_panel
        )
        self.right_toggle_btn.grid(row=0, column=0, sticky="ns", padx=(0, 5))
        
        # Main panel
        self.settings_panel = ctk.CTkFrame(self.right_container, corner_radius=15)
        self.settings_panel.grid(row=0, column=1, sticky="nsew")
        
        # Tab view
        self.settings_tabs = ctk.CTkTabview(self.settings_panel)
        self.settings_tabs.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Add tabs
        self.settings_tabs.add("Model & Settings")
        self.settings_tabs.add("Appearance")
        self.settings_tabs.add("TTS")
        self.settings_tabs.add("Advanced")
        self.settings_tabs.add("Attachments")
        
        # Populate tabs
        combined_tab = self.settings_tabs.tab("Model & Settings")
        scroll = ctk.CTkScrollableFrame(combined_tab)
        scroll.pack(fill="both", expand=True)
        self.create_model_settings(scroll)
        ctk.CTkFrame(scroll, height=2, fg_color="gray30").pack(fill="x", pady=20)
        self.create_parameters_settings(scroll)
        self.create_appearance_settings(self.settings_tabs.tab("Appearance"))
        self.create_tts_settings(self.settings_tabs.tab("TTS"))
        self.create_advanced_settings(self.settings_tabs.tab("Advanced"))
        self.create_attachments_tab(self.settings_tabs.tab("Attachments"))
    
    def create_model_settings(self, parent):
        """Create model selection settings tab"""
        ctk.CTkLabel(
            parent,
            text="Model",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        # Provider
        ctk.CTkLabel(parent, text="Provider:").pack(anchor="w", pady=(5, 0))
        
        providers = ["z.ai", "Anthropic", "DeepSeek", "Google Gemini", "Groq", "Local (Ollama)", "vLLM (local)", "Mistral", "OpenAI", "OpenRouter", "Perplexity", "xAI"]
        
        self.provider_menu = ctk.CTkComboBox(
            parent,
            values=providers,
            variable=self.provider_var,
            corner_radius=10,
            command=lambda v: self.on_provider_change()
        )
        self.provider_menu.pack(fill="x", pady=5)
        
        # Model
        ctk.CTkLabel(parent, text="Model:").pack(anchor="w", pady=(10, 0))
        
        self.model_combobox = ctk.CTkComboBox(
            parent,
            values=["Loading..."],
            variable=self.selected_model,
            corner_radius=10
        )
        self.model_combobox.pack(fill="x", pady=5)
        
        # Refresh button
        ctk.CTkButton(
            parent,
            text="⟳ Refresh Models",
            corner_radius=8,
            command=self.load_models
        ).pack(pady=10)
        
        # Local settings for Ollama
        self.local_settings_frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.local_settings_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(self.local_settings_frame, text="Local Server URL:").pack(anchor="w")
        self.local_url_entry = ctk.CTkEntry(
            self.local_settings_frame,
            textvariable=self.local_base_url,
            placeholder_text="http://localhost:11434"
        )
        self.local_url_entry.pack(fill="x", pady=5)
        
        # Hide by default
        self.local_settings_frame.pack_forget()
        
        # z.ai endpoint selector (chat GLM API vs Coding Plan)
        self.zai_endpoint_frame = ctk.CTkFrame(parent, fg_color="transparent")
        
        ctk.CTkLabel(self.zai_endpoint_frame, text="z.ai Endpoint:").pack(anchor="w")
        self.zai_endpoint_menu = ctk.CTkComboBox(
            self.zai_endpoint_frame,
            values=["coding", "chat"],
            variable=self.zai_endpoint_var,
            corner_radius=10,
            command=lambda v: self.load_models()
        )
        self.zai_endpoint_menu.pack(fill="x", pady=5)
        
        ctk.CTkLabel(
            self.zai_endpoint_frame,
            text="coding = Coding Plan (subscription) · chat = pay-as-you-go GLM API",
            font=ctk.CTkFont(size=11),
            justify="left"
        ).pack(anchor="w")
        
        # Shown only when provider == z.ai (initial state set in on_provider_change)
        if self.provider_var.get() == "z.ai":
            self.zai_endpoint_frame.pack(fill="x", pady=10)
    
    def create_parameters_settings(self, parent):
        """Create parameters settings tab"""
        ctk.CTkLabel(
            parent,
            text="Parameters",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        # Temperature with labels
        temp_frame = ctk.CTkFrame(parent, fg_color="transparent")
        temp_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(temp_frame, text="Temperature:").pack(anchor="w")
        
        temp_slider_frame = ctk.CTkFrame(temp_frame, fg_color="transparent")
        temp_slider_frame.pack(fill="x")
        
        ctk.CTkLabel(temp_slider_frame, text="Precise").pack(side="left")
        temp_slider = ctk.CTkSlider(
            temp_slider_frame,
            from_=0,
            to=2,
            variable=self.temperature
        )
        temp_slider.pack(side="left", fill="x", expand=True, padx=10)
        ctk.CTkLabel(temp_slider_frame, text="Creative").pack(side="left")
        
        # Temperature value display
        self.temp_value_label = ctk.CTkLabel(temp_frame, text=f"{self.temperature.get():.1f}")
        self.temp_value_label.pack(anchor="w", pady=(5, 0))
        temp_slider.configure(command=lambda v: self.temp_value_label.configure(text=f"{v:.1f}"))
        
        # Max tokens with presets
        ctk.CTkLabel(parent, text="Max Tokens:").pack(anchor="w", pady=(10, 0))
        
        # Token value presets in ONE ROW
        token_frame = ctk.CTkFrame(parent, fg_color="transparent")
        token_frame.pack(fill="x", pady=5)
        
        token_values = ["256", "512", "1K", "2K", "4K", "8K", "16K", "32K", "64K", "128K"]
        for value in token_values:
            btn = ctk.CTkButton(
                token_frame,
                text=value,
                width=45,  # Reduced width to fit all in one line
                height=30,
                corner_radius=6,
                command=lambda v=value: self.set_max_tokens(v)
            )
            btn.pack(side="left", padx=2)
        
        # Top P
        self.create_slider(parent, "Top P:", self.top_p, 0, 1, 0.05)
        
        # Penalties
        self.create_slider(parent, "Presence Penalty:", self.presence_penalty, -2, 2, 0.1)
        self.create_slider(parent, "Frequency Penalty:", self.frequency_penalty, -2, 2, 0.1)
        
        # Advanced parameters (Open WebUI-style, schema follows selected provider)
        ctk.CTkLabel(
            parent,
            text="Advanced Parameters",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(anchor="w", pady=(24, 0))
        
        ctk.CTkLabel(
            parent,
            text=f"Schema: {getattr(self, '_param_schema', 'universal')} · follows the selected provider · empty fields are not sent",
            font=ctk.CTkFont(size=11),
            justify="left"
        ).pack(anchor="w", pady=(0, 4))
        
        self.advanced_params_frame = ctk.CTkFrame(parent, fg_color="transparent")
        self.advanced_params_frame.pack(fill="x", pady=5)
        self._populate_advanced_params(self.advanced_params_frame)
        
        # Stream responses toggle
        stream_frame = ctk.CTkFrame(parent, fg_color="transparent")
        stream_frame.pack(fill="x", pady=20)
        
        ctk.CTkLabel(stream_frame, text="Stream Responses:").pack(side="left")
        ctk.CTkSwitch(stream_frame, variable=self.stream_responses).pack(side="right")
    
    def create_appearance_settings(self, parent):
        """Create appearance settings tab"""
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True)
        
        # Background
        ctk.CTkLabel(scroll_frame, text="Background", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        
        # Background opacity slider
        opacity_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        opacity_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(opacity_frame, text="Background Opacity:").pack(anchor="w")
        
        opacity_slider = ctk.CTkSlider(
            opacity_frame,
            from_=0,
            to=1,
            variable=self.background_opacity,
            command=self.update_background_opacity
        )
        opacity_slider.pack(fill="x", pady=5)
        
        self.opacity_label = ctk.CTkLabel(
            opacity_frame,
            text=f"{int(self.background_opacity.get() * 100)}%"
        )
        self.opacity_label.pack(anchor="w")
        
        # Font size slider
        ctk.CTkLabel(scroll_frame, text="Font Size:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(20, 0))
        
        font_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        font_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(font_frame, text="A", font=("", 12)).pack(side="left")
        
        self.font_size_var = tk.IntVar(value=FONT_SIZES["normal"])
        font_slider = ctk.CTkSlider(
            font_frame,
            from_=10,
            to=24,
            variable=self.font_size_var,
            command=self.update_font_sizes
        )
        font_slider.pack(side="left", fill="x", expand=True, padx=10)
        
        ctk.CTkLabel(font_frame, text="A", font=("", 20)).pack(side="left")
        
        # Theme selection
        ctk.CTkLabel(scroll_frame, text="Theme:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(20, 0))
        
        theme_values = ["macOS Dark", "Gray Dark", "Blue Dark", "Ocean", "Midnight", "Forest"]
        self.theme_var = tk.StringVar(value=self.config.get("theme", "macOS Dark"))
        theme_menu = ctk.CTkComboBox(
            scroll_frame,
            values=theme_values,
            variable=self.theme_var,
            command=self.change_theme
        )
        theme_menu.pack(fill="x", pady=10)
        
        # Message display options
        ctk.CTkLabel(scroll_frame, text="Message Display:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(20, 0))
        
        self.show_timestamps = tk.BooleanVar(value=self.config.get("show_timestamps", True))
        ctk.CTkCheckBox(
            scroll_frame,
            text="Show timestamps",
            variable=self.show_timestamps
        ).pack(anchor="w", pady=5)
        
        self.show_token_counts = tk.BooleanVar(value=self.config.get("show_token_counts", True))
        ctk.CTkCheckBox(
            scroll_frame,
            text="Show token counts",
            variable=self.show_token_counts
        ).pack(anchor="w", pady=5)
    
    def create_attachments_tab(self, parent):
        """Create attachments management tab"""
        ctk.CTkLabel(
            parent,
            text="Attachments",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(anchor="w", pady=(0, 10))
        
        # Info
        info_text = ctk.CTkLabel(
            parent,
            text="Files attached to the current conversation",
            font=ctk.CTkFont(size=FONT_SIZES["small"]),
            text_color=("gray60", "gray40")
        )
        info_text.pack(anchor="w", pady=(0, 10))
        
        # Attachments list
        self.attachments_list_frame = ctk.CTkScrollableFrame(
            parent,
            corner_radius=10,
            fg_color=("gray90", "gray20")
        )
        self.attachments_list_frame.pack(fill="both", expand=True, pady=10)
        
        # Clear all button
        ctk.CTkButton(
            parent,
            text="Clear All Attachments",
            corner_radius=8,
            fg_color="#FF4444",
            hover_color="#FF0000",
            command=self.clear_all_attachments
        ).pack(pady=10)
        
        # Update attachments list
        self.update_attachments_list()
    
    def update_attachments_list(self):
        """Update the attachments list in the tab"""
        # Clear existing
        for widget in self.attachments_list_frame.winfo_children():
            widget.destroy()
        
        if not self.current_conversation_id:
            ctk.CTkLabel(
                self.attachments_list_frame,
                text="No conversation selected",
                font=ctk.CTkFont(size=FONT_SIZES["small"]),
                text_color=("gray60", "gray40")
            ).pack(pady=20)
            return
        
        # Get attachments from database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, filename, file_type, file_size, created_at 
            FROM attachments 
            WHERE conversation_id = ?
            ORDER BY created_at DESC
        """, (self.current_conversation_id,))
        attachments = cursor.fetchall()
        conn.close()
        
        if not attachments:
            ctk.CTkLabel(
                self.attachments_list_frame,
                text="No attachments in this conversation",
                font=ctk.CTkFont(size=FONT_SIZES["small"]),
                text_color=("gray60", "gray40")
            ).pack(pady=20)
            return
        
        # Display attachments
        for att_id, filename, file_type, file_size, created_at in attachments:
            att_frame = ctk.CTkFrame(self.attachments_list_frame, corner_radius=10)
            att_frame.pack(fill="x", pady=5, padx=10)
            
            # Icon
            if file_type and file_type.startswith("image/"):
                icon = "🖼"
            elif file_type == "application/pdf":
                icon = "📄"
            else:
                icon = "📎"
            
            # Info
            info_frame = ctk.CTkFrame(att_frame, fg_color="transparent")
            info_frame.pack(side="left", fill="x", expand=True, padx=10, pady=10)
            
            ctk.CTkLabel(
                info_frame,
                text=f"{icon} {filename}",
                font=ctk.CTkFont(size=FONT_SIZES["normal"], weight="bold"),
                anchor="w"
            ).pack(anchor="w")
            
            size_kb = file_size / 1024 if file_size else 0
            ctk.CTkLabel(
                info_frame,
                text=f"{size_kb:.1f} KB • {created_at[:10]}",
                font=ctk.CTkFont(size=FONT_SIZES["small"]),
                text_color=("gray60", "gray40"),
                anchor="w"
            ).pack(anchor="w")
            
            # Delete button
            ctk.CTkButton(
                att_frame,
                text="Delete",
                width=70,
                height=30,
                corner_radius=6,
                fg_color="#FF4444",
                hover_color="#FF0000",
                command=lambda aid=att_id: self.delete_attachment(aid)
            ).pack(side="right", padx=10)
    
    def delete_attachment(self, attachment_id):
        """Delete a specific attachment"""
        if messagebox.askyesno("Delete Attachment", "Are you sure you want to delete this attachment?"):
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM attachments WHERE id = ?", (attachment_id,))
            conn.commit()
            conn.close()
            
            self.update_attachments_list()
            self.update_status("Attachment deleted")
    
    def clear_all_attachments(self):
        """Clear all attachments for current conversation"""
        if not self.current_conversation_id:
            return
        
        if messagebox.askyesno("Clear Attachments", "Delete all attachments from this conversation?"):
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM attachments WHERE conversation_id = ?",
                         (self.current_conversation_id,))
            conn.commit()
            conn.close()
            
            self.update_attachments_list()
            self.update_status("All attachments cleared")
    
    def create_slider(self, parent, label, variable, from_, to, resolution):
        """Create a labeled slider with value display"""
        ctk.CTkLabel(parent, text=label).pack(anchor="w", pady=(10, 0))
        
        slider_frame = ctk.CTkFrame(parent, fg_color="transparent")
        slider_frame.pack(fill="x", pady=5)
        
        slider = ctk.CTkSlider(
            slider_frame,
            from_=from_,
            to=to,
            variable=variable,
            corner_radius=10
        )
        slider.pack(side="left", fill="x", expand=True)
        
        value_label = ctk.CTkLabel(
            slider_frame,
            text=f"{variable.get():.2f}",
            width=60
        )
        value_label.pack(side="right", padx=(10, 0))
        
        def update_label(*args):
            value_label.configure(text=f"{variable.get():.2f}")
        variable.trace("w", update_label)
    
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = ctk.CTkFrame(self, height=35, corner_radius=0, fg_color=("gray85", "gray20"))
        self.status_bar.grid(row=1, column=0, columnspan=3, sticky="ew")
        
        # Status text
        self.status_text = ctk.CTkLabel(
            self.status_bar,
            text="Ready",
            font=ctk.CTkFont(size=FONT_SIZES["small"])
        )
        self.status_text.pack(side="left", padx=20)
        
        # Session cost
        self.session_cost_label = ctk.CTkLabel(
            self.status_bar,
            text="Session: $0.0000",
            font=ctk.CTkFont(size=FONT_SIZES["small"]),
            text_color="#10B981"
        )
        self.session_cost_label.pack(side="right", padx=20)
        
        # Connection indicator
        self.connection_indicator = ctk.CTkLabel(
            self.status_bar,
            text="●",
            font=ctk.CTkFont(size=14),
            text_color="#10B981"
        )
        self.connection_indicator.pack(side="right", padx=10)
    
    def create_message_widget(self, role, content, timestamp=None, tokens=0, cost=0.0, attachments=None, streaming=False):
        """Create a message widget with iMessage-style dynamic bubbles"""
        msg_container = ctk.CTkFrame(self.messages_frame, fg_color="transparent")
        msg_container.pack(fill="x", padx=20, pady=8)  # Add vertical spacing between messages
        
        # Store message data
        msg_container.message_content = content
        msg_container.message_role = role
        
        if role == "user":
            # Container for right-aligned content
            alignment_frame = ctk.CTkFrame(msg_container, fg_color="transparent")
            alignment_frame.pack(fill="x")
            
            # Calculate bubble width based on content
            # Rough estimate: ~10 pixels per character, max 500px, min 60px
            content_width = min(max(len(content) * 8 + 40, 60), 500)
            
            # For multi-line content, use a more sophisticated calculation
            lines = content.split('\n')
            max_line_length = max(len(line) for line in lines)
            line_count = len(lines)
            if line_count > 1:
                content_width = min(max(max_line_length * 8 + 40, 100), 600)
            
            # Create bubble wrapper for custom corners
            bubble_wrapper = ctk.CTkFrame(alignment_frame, fg_color="transparent")
            bubble_wrapper.pack(side="right", padx=(50, 0))
            
            # Create bubble with specific corner radius
            # CTkFrame doesn't support individual corner radius, so we'll use a workaround
            bubble = ctk.CTkFrame(
                bubble_wrapper,
                corner_radius=18,
                fg_color=("#007AFF", "#0051D5"),
                width=content_width
            )
            bubble.pack()
            bubble.pack_propagate(False)  # Prevent bubble from shrinking
            
            # Add a small square overlay in top-right to make that corner square
            corner_fix = ctk.CTkFrame(
                bubble_wrapper,
                width=18,
                height=18,
                fg_color=("#007AFF", "#0051D5"),
                corner_radius=0
            )
            corner_fix.place(relx=1.0, x=-18, y=0)  # Position at top-right
            
            # Message text - NO expand or fill
            msg_label = ctk.CTkLabel(
                bubble,
                text=content,
                font=ctk.CTkFont(size=FONT_SIZES["normal"]),
                text_color="white",
                wraplength=content_width - 30,
                justify="left",
                anchor="w"
            )
            msg_label.pack(padx=12, pady=8)  # Fixed padding, no expand
            
            # Adjust bubble height based on content
            if line_count == 1:
                bubble.configure(height=36)  # Single line height
            else:
                # Calculate height based on lines
                bubble.configure(height=max(36, line_count * 24 + 16))
            
            # Attachments
            if attachments:
                for attachment in attachments:
                    att_label = ctk.CTkLabel(
                        bubble,
                        text=f"📎 {attachment['name']}",
                        font=ctk.CTkFont(size=FONT_SIZES["small"]),
                        text_color="white",
                        cursor="hand2"
                    )
                    att_label.pack(padx=12, pady=(0, 5))
            
        else:  # Assistant
            # Gemini-style: no bubble, just icon + text
            # Container for the whole message
            assistant_container = ctk.CTkFrame(msg_container, fg_color="transparent")
            assistant_container.pack(fill="x", anchor="w")
            
            # Header with icon and model name
            header_frame = ctk.CTkFrame(assistant_container, fg_color="transparent")
            header_frame.pack(fill="x", pady=(0, 8))
            
            # Icon
            icon_label = ctk.CTkLabel(
                header_frame,
                text="✨",
                font=ctk.CTkFont(size=20),
                width=30
            )
            icon_label.pack(side="left", padx=(0, 8))
            
            # Model name
            model_label = ctk.CTkLabel(
                header_frame,
                text=self.selected_model.get() or "Assistant",
                font=ctk.CTkFont(size=FONT_SIZES["small"], weight="bold"),
                text_color=("gray60", "gray40")
            )
            model_label.pack(side="left")
            
            # Content container (indented to align with text)
            content_container = ctk.CTkFrame(assistant_container, fg_color="transparent")
            content_container.pack(fill="x", padx=(38, 20))  # Indent to align with icon
            
            if streaming:
                # Streaming text widget
                text_widget = ctk.CTkTextbox(
                    content_container,
                    wrap="word",
                    font=ctk.CTkFont(size=FONT_SIZES["normal"]),
                    fg_color="transparent",
                    height=50,
                    activate_scrollbars=False
                )
                text_widget.pack(fill="x", anchor="w")
                msg_container.text_widget = text_widget
                self.current_response_widget = text_widget
                msg_container.content_container = content_container
            else:
                # Regular content
                if self.markdown_enabled.get() and (self.has_code_blocks(content) or self.has_markdown(content)):
                    self.render_markdown_content(content_container, content, fg_color="transparent")
                else:
                    # Plain text label
                    msg_text = ctk.CTkLabel(
                        content_container,
                        text=content,
                        font=ctk.CTkFont(size=FONT_SIZES["normal"]),
                        wraplength=min(int(self.messages_frame.winfo_width() * 0.8), 700),
                        justify="left",
                        anchor="w"
                    )
                    msg_text.pack(anchor="w")
            
            # Action buttons
            if not streaming:
                actions_frame = ctk.CTkFrame(assistant_container, fg_color="transparent")
                actions_frame.pack(fill="x", padx=(38, 20), pady=(8, 0))
                
                action_buttons = [
                    ("🔀", "Fork conversation from here", lambda: self.fork_conversation_from_message(msg_container)),
                    ("🔄", "Regenerate", lambda: self.regenerate_message(msg_container)),
                    ("📋", "Copy", lambda: self.copy_message(content)),
                    ("🔊", "Read aloud", lambda: self.play_tts(content)),
                    ("🗑️", "Delete message", lambda: self.delete_single_message(msg_container)),
                ]
                
                for icon, tooltip, command in action_buttons:
                    btn = ctk.CTkButton(
                        actions_frame,
                        text=icon,
                        width=32,
                        height=32,
                        corner_radius=16,
                        fg_color="transparent",
                        hover_color=("gray85", "gray25") if icon != "🗑️" else ("#FF4444", "#CC0000"),
                        command=command
                    )
                    btn.pack(side="left", padx=(0, 4))
                    self.create_tooltip(btn, tooltip)
        
        self.message_widgets.append(msg_container)
        return msg_container
    
    
    def setup_keyboard_shortcuts(self):
        """Setup keyboard shortcuts"""
        # File shortcuts
        self.bind("<Command-n>", lambda e: self.create_new_conversation())
        self.bind("<Shift-Command-n>", lambda e: self.create_folder())
        self.bind("<Command-w>", lambda e: self.close_window())
        
        # Edit shortcuts
        self.bind("<Command-c>", lambda e: self.copy_selection())
        self.bind("<Command-r>", lambda e: self.regenerate_last_message())
        self.bind("<Shift-Command-c>", lambda e: self.copy_last_response())
        self.bind("<Shift-Command-x>", lambda e: self.copy_and_close())
        self.bind("<Command-e>", lambda e: self.edit_last_message())
        self.bind("<Command-f>", lambda e: self.search_in_chat())
        self.bind("<Shift-Command-f>", lambda e: self.search_all_chats())
        
        # View shortcuts
        self.bind("<Command-slash>", lambda e: self.toggle_status_bar())
        self.bind("<Command-plus>", lambda e: self.increase_font_size())
        self.bind("<Command-equal>", lambda e: self.increase_font_size())
        self.bind("<Command-0>", lambda e: self.reset_font_size())
        self.bind("<Command-minus>", lambda e: self.decrease_font_size())
        self.bind("<Shift-Command-1>", lambda e: self.show_chat_view("active"))
        self.bind("<Shift-Command-2>", lambda e: self.show_chat_view("favorites"))
        self.bind("<Shift-Command-3>", lambda e: self.show_chat_view("inline"))
        self.bind("<Shift-Command-0>", lambda e: self.show_chat_view("archived"))
        self.bind("<Command-s>", lambda e: self.toggle_left_panel())
        
        # Conversation shortcuts
        self.bind("<Shift-Command-k>", lambda e: self.reset_context())
        self.bind("<Shift-Command-bracketright>", lambda e: self.select_next_conversation())
        self.bind("<Shift-Command-bracketleft>", lambda e: self.select_previous_conversation())
        self.bind("<grave><Shift-Command-k>", lambda e: self.delete_all_messages())
        self.bind("<Shift-Command-BackSpace>", lambda e: self.delete_current_conversation())
        
        # Other shortcuts
        self.bind("<Escape>", lambda e: self.stop_generation() if self.is_generating else None)
        self.bind("<Command-m>", lambda e: self.iconify())
    
    # --- Event Handlers ---
    def update_input_height(self, event=None):
        """Auto-expand input textbox based on content"""
        content = self.message_input.get("1.0", "end-1c")
        lines = content.count('\n') + 1
        new_height = min(max(40, lines * 25), 200)
        self.message_input.configure(height=new_height)
        self.update_input_counter()
    
    def on_conversation_select(self, conv_id):
        """Handle conversation selection"""
        self.load_conversation(conv_id)
    
    def _refresh_advanced_params(self):
        """Swap advanced param vars when the provider schema changes, preserving shared values."""
        new_schema = PARAM_SCHEMA_FOR_PROVIDER.get(self.provider_var.get(), "universal")
        if new_schema == getattr(self, "_param_schema", None):
            return
        old_vals = {}
        for k, v in self.advanced_params.items():
            try:
                old_vals[k] = v.get()
            except Exception:
                pass
        self._param_schema = new_schema
        self.advanced_params = {}
        for d in ADVANCED_PARAM_DEFS[new_schema]:
            k = d["key"]
            val = old_vals.get(k, d["default"])
            if d["type"] == "slider":
                try:
                    var = tk.DoubleVar(value=float(val))
                except (TypeError, ValueError):
                    var = tk.DoubleVar(value=float(d["default"]))
            else:
                var = tk.StringVar(value="" if val is None else str(val))
            self.advanced_params[k] = var
        # Rebuild the Advanced tab UI if the settings dialog is open
        try:
            frame = getattr(self, "advanced_params_frame", None)
            if frame is not None and frame.winfo_exists():
                for w in frame.winfo_children():
                    w.destroy()
                self._populate_advanced_params(frame)
        except tk.TclError:
            pass

    def _populate_advanced_params(self, parent):
        """Render advanced parameter controls for the active schema."""
        schema = getattr(self, "_param_schema", "universal")
        for d in ADVANCED_PARAM_DEFS[schema]:
            k = d["key"]
            var = self.advanced_params.get(k)
            if var is None:
                continue
            if d["type"] == "slider":
                frame = ctk.CTkFrame(parent, fg_color="transparent")
                frame.pack(fill="x", pady=(8, 0))
                ctk.CTkLabel(frame, text=d["label"]).pack(anchor="w")
                row = ctk.CTkFrame(frame, fg_color="transparent")
                row.pack(fill="x")
                steps = max(1, int(round((d["max"] - d["min"]) / d["step"])))
                slider = ctk.CTkSlider(
                    row, from_=d["min"], to=d["max"],
                    number_of_steps=steps, variable=var
                )
                slider.pack(side="left", fill="x", expand=True, padx=(0, 8))
                vlabel = ctk.CTkLabel(row, text=f"{float(var.get()):g}", width=72)
                vlabel.pack(side="right")
                slider.configure(command=lambda v, lb=vlabel: lb.configure(text=f"{float(v):g}"))
            else:
                ctk.CTkLabel(parent, text=d["label"]).pack(anchor="w", pady=(10, 0))
                ctk.CTkEntry(
                    parent, textvariable=var,
                    placeholder_text=d.get("placeholder", "")
                ).pack(fill="x", pady=2)

    def on_provider_change(self):
        """Handle provider change"""
        provider = self.provider_var.get()
        
        # Show/hide local settings
        if provider == "Local (Ollama)":
            self.local_settings_frame.pack(fill="x", pady=10)
        else:
            self.local_settings_frame.pack_forget()
        
        # Show/hide z.ai endpoint selector (chat API vs Coding Plan)
        if hasattr(self, "zai_endpoint_frame"):
            if provider == "z.ai":
                self.zai_endpoint_frame.pack(fill="x", pady=10)
            else:
                self.zai_endpoint_frame.pack_forget()
        
        # Swap advanced parameter set if this provider uses a different schema
        self._refresh_advanced_params()
        
        self.load_models()
    
    def _on_search_changed(self, *args):
        """Handle search text change"""
        search_term = self.search_var.get().lower()
        for widget in self.conversations_list.winfo_children():
            widget.destroy()
        
        for conv_id, title in self.conversations:
            if not search_term or search_term in title.lower():
                self.create_conversation_item(conv_id, title)
    
    # --- Core Functionality ---
    def load_conversations(self):
        """Load conversations from database"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Build query based on settings
        query = """
            SELECT id, title, last_active_at, created_at, total_cost, pinned, is_hidden
            FROM conversations 
            WHERE archived = 0
        """
        
        if not self.show_hidden_chats.get():
            query += " AND is_hidden = 0"
        
        # Sort order
        sort_field = {
            "date_edited": "last_active_at",
            "date_created": "created_at",
            "title": "title"
        }.get(self.sort_by.get(), "last_active_at")
        
        order = "DESC" if self.sort_order.get() == "newest_first" else "ASC"
        query += f" ORDER BY pinned DESC, {sort_field} {order}"
        
        cursor.execute(query)
        conversations = cursor.fetchall()
        conn.close()
        
        self.conversations = [(c[0], c[1]) for c in conversations]
        
        # Clear and repopulate list
        for widget in self.conversations_list.winfo_children():
            widget.destroy()
        
        for conv in conversations:
            self.create_conversation_item(conv[0], conv[1], conv[5])
    
    def create_conversation_item(self, conv_id, title, pinned=False):
        """Create a conversation list item"""
        item_frame = ctk.CTkFrame(self.conversations_list, fg_color="transparent", height=40)
        item_frame.pack(fill="x", pady=2)
        item_frame.pack_propagate(False)
        
        # Store reference for updates
        item_frame.conv_id = conv_id
        item_frame.original_title = title
        
        # Title button
        title_btn = ctk.CTkButton(
            item_frame,
            text=("📌 " if pinned else "") + title,
            font=ctk.CTkFont(size=FONT_SIZES["normal"]),
            height=40,
            corner_radius=10,
            fg_color="transparent",
            hover_color=("gray80", "gray30"),
            anchor="w",
            command=lambda: self.on_conversation_select(conv_id)
        )
        title_btn.pack(side="left", fill="both", expand=True)
        
        # Delete button
        delete_btn = ctk.CTkButton(
            item_frame,
            text="×",
            width=25,
            height=25,
            fg_color="#FF4444",
            hover_color="#FF0000",
            command=lambda: self.delete_conversation(conv_id)
        )
        delete_btn.pack(side="right")
        
        # Store button reference for editing
        item_frame.title_btn = title_btn
        
        # Double-click to rename
        title_btn.bind("<Double-Button-1>", lambda e: self.start_rename(item_frame, conv_id, title))
        
        # Right-click menu
        title_btn.bind("<Button-3>", lambda e: self.show_conversation_menu(e, conv_id))
    
    def load_conversation(self, conversation_id):
        """Load a specific conversation with proper cleanup"""
        self.current_conversation_id = conversation_id
        self.conversation_messages = []
        
        # Properly clear current messages to prevent memory leak
        for widget in self.message_widgets:
            # Clear any references
            if hasattr(widget, 'message_content'):
                delattr(widget, 'message_content')
            if hasattr(widget, 'message_role'):
                delattr(widget, 'message_role')
            # Destroy all children first
            for child in widget.winfo_children():
                child.destroy()
            # Then destroy the widget
            widget.destroy()
        
        # Clear the list
        self.message_widgets.clear()
        
        # Force garbage collection
        gc.collect()
        
        # Load conversation details
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Get conversation info
        cursor.execute("SELECT title, system_prompt, llm_model, total_cost FROM conversations WHERE id = ?", 
                      (conversation_id,))
        conv_info = cursor.fetchone()
        if conv_info:
            self.chat_title.configure(text=conv_info[0])
            self.system_prompt.delete("1.0", "end")
            self.system_prompt.insert("1.0", conv_info[1] or "")
            if conv_info[2]:
                self.selected_model.set(conv_info[2])
            self.update_token_display()
        
        # Get messages
        cursor.execute("""
            SELECT role, content, timestamp, tokens_used, cost, attachments
            FROM messages 
            WHERE conversation_id = ? 
            ORDER BY timestamp
        """, (conversation_id,))
        messages = cursor.fetchall()
        
        # Store messages for context
        for msg in messages:
            self.conversation_messages.append({
                "role": msg[0],
                "content": msg[1]
            })
        
        # Load draft
        cursor.execute("SELECT content FROM drafts WHERE conversation_id = ?",
                      (conversation_id,))
        draft = cursor.fetchone()
        if draft and hasattr(self, 'message_input'):
            self.message_input.delete("1.0", "end")
            self.message_input.insert("1.0", draft[0])
            self.update_input_counter()
        
        conn.close()
        
        # Display messages
        for msg in messages:
            attachments = json.loads(msg[5]) if msg[5] else None
            self.create_message_widget(msg[0], msg[1], msg[2], msg[3], msg[4], attachments)
        
        # Scroll to bottom
        self.messages_frame._parent_canvas.yview_moveto(1.0)
        
        # Update status
        self.update_status(f"Loaded: {conv_info[0] if conv_info else 'Unknown'}")
        
        # Update attachments tab
        if hasattr(self, 'attachments_list_frame'):
            self.update_attachments_list()
    
    def create_new_conversation(self):
        """Create a new conversation"""
        # Save current draft
        if self.current_conversation_id:
            self.save_draft()
        
        # Create new conversation
        conn = get_db_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO conversations (title, created_at, last_active_at, system_prompt)
            VALUES (?, ?, ?, ?)
        """, ("New Conversation", now, now, self.system_prompt.get("1.0", "end-1c").strip()))
        conversation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Load new conversation
        self.load_conversations()
        self.load_conversation(conversation_id)
        
        # Schedule auto-title generation
        self.schedule_auto_title(conversation_id)
        
        # Clear input and focus
        self.message_input.delete("1.0", "end")
        self.message_input.focus_set()
    
    def create_temporary_conversation(self):
        """Create a temporary conversation that won't be saved"""
        # Similar to new conversation but with is_temporary flag
        conn = get_db_connection()
        cursor = conn.cursor()
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO conversations (title, created_at, last_active_at, system_prompt, is_temporary)
            VALUES (?, ?, ?, ?, 1)
        """, ("Temporary Chat", now, now, self.system_prompt.get("1.0", "end-1c").strip()))
        conversation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        self.load_conversations()
        self.load_conversation(conversation_id)
        self.message_input.focus_set()
    
    def send_message(self, event=None):
        """Send a message"""
        if self.is_generating:
            return "break"
        
        message = self.message_input.get("1.0", "end-1c").strip()
        
        if not message:
            return "break"
        
        # Clear input
        self.message_input.delete("1.0", "end")
        self.update_input_counter()
        
        # Get attachments
        attachments = self.attached_files.copy() if self.attached_files else None
        self.clear_attachments()
        
        # Add user message
        self.add_message("user", message, attachments=attachments)
        
        # Generate response
        self.generate_response(message, attachments)
        
        return "break"
    
    def add_message(self, role, content, save_to_db=True, attachments=None):
        """Add a message to the conversation"""
        # Count tokens and estimate cost
        tokens = self.count_tokens(content)
        cost = self.estimate_cost(tokens, role)
        
        # Create widget
        timestamp = datetime.now().strftime("%H:%M")
        self.create_message_widget(role, content, timestamp, tokens, cost, attachments)
        
        # Add to conversation messages
        self.conversation_messages.append({
            "role": role,
            "content": content
        })
        
        # Save to database
        if save_to_db and self.current_conversation_id:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            attachments_json = json.dumps(attachments) if attachments else None
            
            cursor.execute("""
                INSERT INTO messages (conversation_id, role, content, timestamp, tokens_used, cost, attachments)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (self.current_conversation_id, role, content, datetime.now().isoformat(), 
                  tokens, cost, attachments_json))
            
            message_id = cursor.lastrowid
            
            # Save attachments to attachments table
            if attachments:
                for att in attachments:
                    cursor.execute("""
                        INSERT INTO attachments (conversation_id, message_id, filename, file_type, file_size, file_data, created_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    """, (self.current_conversation_id, message_id, att['name'], att['type'], 
                          att['size'], att['data'], datetime.now().isoformat()))
            
            # Update conversation
            cursor.execute("""
                UPDATE conversations 
                SET last_active_at = ?, 
                    total_tokens = total_tokens + ?,
                    total_cost = total_cost + ?
                WHERE id = ?
            """, (datetime.now().isoformat(), tokens, cost, self.current_conversation_id))
            
            # Auto-generate title
            if role == "user":
                cursor.execute("SELECT title FROM conversations WHERE id = ?", 
                             (self.current_conversation_id,))
                title = cursor.fetchone()[0]
                if title == "New Conversation":
                    new_title = content[:50] + "..." if len(content) > 50 else content
                    cursor.execute("UPDATE conversations SET title = ? WHERE id = ?",
                                 (new_title, self.current_conversation_id))
                    self.chat_title.configure(text=new_title)
                    self.load_conversations()
            
            conn.commit()
            conn.close()
        
        # Update displays
        self.update_token_display()
        self.update_cost_display(cost)
        
        # Update attachments tab
        if hasattr(self, 'attachments_list_frame'):
            self.update_attachments_list()
        
        # Scroll to bottom
        self.messages_frame._parent_canvas.yview_moveto(1.0)
    
    def generate_response(self, user_message, attachments=None):
        """Generate AI response"""
        self.is_generating = True
        self.show_stop_button()
        self.update_status("Generating response...")
        
        # Create streaming message widget
        if self.stream_responses.get():
            timestamp = datetime.now().strftime("%H:%M")
            msg_widget = self.create_message_widget("assistant", "", timestamp, streaming=True)
        
        # Start generation in thread
        thread = threading.Thread(
            target=self._generate_response_thread, 
            args=(user_message, attachments, msg_widget if self.stream_responses.get() else None),
            daemon=True
        )
        thread.start()
    
    def check_rate_limit(self, provider):
        """Check if we're within rate limits"""
        if provider not in self.rate_limits:
            return True
        
        now = time.time()
        window = self.rate_limits[provider]["window"]
        limit = self.rate_limits[provider]["requests"]
        
        if provider not in self.rate_limit_tracker:
            self.rate_limit_tracker[provider] = []
        
        # Remove old requests outside window
        self.rate_limit_tracker[provider] = [
            t for t in self.rate_limit_tracker[provider] 
            if now - t < window
        ]
        
        # Check if we're at limit
        if len(self.rate_limit_tracker[provider]) >= limit:
            return False
        
        # Add current request
        self.rate_limit_tracker[provider].append(now)
        return True
    
    def _generate_response_thread(self, user_message, attachments, streaming_widget=None):
        """Generate response in thread"""
        try:
            # Get settings
            provider = self.provider_var.get()
            model = self.selected_model.get()
            system_prompt = self.system_prompt.get("1.0", "end-1c").strip()
            
            # Save model to conversation
            if self.current_conversation_id:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("UPDATE conversations SET llm_model = ? WHERE id = ?",
                             (model, self.current_conversation_id))
                # Persist system-prompt edits so the persona survives restarts and
                # conversation switches (previously the box content was lost, and
                # users re-pasting it into the chat input sent it as a user message).
                cursor.execute("UPDATE conversations SET system_prompt = ? WHERE id = ?",
                             (system_prompt, self.current_conversation_id))
                conn.commit()
                conn.close()
            
            # Prepare messages
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            
            # Add conversation history with context limit
            context_messages = self.get_context_messages()
            for msg in context_messages[:-1]:  # Exclude last user message
                messages.append(msg)
            
            # Add current message with attachments
            if attachments and provider in ["OpenAI", "Google Gemini"]:
                # Handle attachments for vision models
                content_parts = [{"type": "text", "text": user_message}]
                for att in attachments:
                    if att["type"].startswith("image/"):
                        content_parts.append({
                            "type": "image_url",
                            "image_url": {"url": f"data:{att['type']};base64,{att['data']}"}
                        })
                messages.append({"role": "user", "content": content_parts})
            else:
                messages.append({"role": "user", "content": user_message})
            
            # Get API key
            api_key_mapping = {
                "OpenAI": "openai",
                "Anthropic": "anthropic",
                "Google Gemini": "google",
                "Groq": "groq",
                "z.ai": "zai",
                "OpenRouter": "openrouter",
                # "Together.ai": "together",  # Commented out
                "Mistral": "mistral",
                "Perplexity": "perplexity",
                "xAI": "xai",
                "DeepSeek": "deepseek",
                # "Meta AI": "meta",  # Commented out
                "Local (Ollama)": None,
                "vLLM (local)": None
            }

            api_key = self.api_keys.get(api_key_mapping.get(provider)) if provider != "Local (Ollama)" else None

            if provider not in ("Local (Ollama)", "vLLM (local)") and not api_key:
                raise Exception(f"{provider} API key not configured")
            
            # Check rate limit
            if not self.check_rate_limit(provider):
                wait_time = self.rate_limits[provider]["window"]
                raise Exception(f"Rate limit reached for {provider}. Please wait {wait_time} seconds.")
            
            # Get provider instance
            provider_instance = self.get_provider_instance(provider, api_key)
            if not provider_instance:
                raise Exception(f"Failed to initialize provider: {provider}")
            
            # Stream callback
            full_response = ""
            def stream_callback(content, is_complete):
                nonlocal full_response
                if not is_complete:
                    if streaming_widget and hasattr(streaming_widget, 'text_widget'):
                        self.after(0, lambda: self._update_streaming_message(streaming_widget.text_widget, content))
                else:
                    full_response = content
            
            # Generate response — bare-payload philosophy: send ONLY explicitly set values.
            # No harness defaults; unset = provider/model default, exactly like raw API calls.
            legacy_kwargs = {}
            for _lk, _lv in (("temperature", self.temperature.get()),
                             ("max_tokens", self.max_tokens.get()),
                             ("top_p", self.top_p.get()),
                             ("presence_penalty", self.presence_penalty.get()),
                             ("frequency_penalty", self.frequency_penalty.get())):
                if _lv and _lv > 0:
                    legacy_kwargs[_lk] = _lv
            advanced = build_generation_params(
                lambda key: self.advanced_params[key].get() if key in self.advanced_params else None,
                provider
            )
            kwargs = {**legacy_kwargs, **advanced}
            kwargs = {k: v for k, v in kwargs.items() if v is not None}
            
            if self.stream_responses.get():
                provider_instance.stream_generate(messages, model, stream_callback, **kwargs)
            else:
                # Non-streaming: collect full response via stream_generate with a capturing callback
                collected: list = []
                def collect_callback(content: str, is_complete: bool) -> None:
                    if is_complete:
                        collected.append(content)
                provider_instance.stream_generate(messages, model, collect_callback, **kwargs)
                full_response = collected[0] if collected else ""
            
            # Finalize message
            if streaming_widget:
                # Update the streaming widget with final content and append to history
                self.after(0, lambda fr=full_response: self._finalize_streaming_message(streaming_widget, fr))
                # Add to in-memory context (finalize only saves to DB, not context list)
                self.conversation_messages.append({
                    "role": "assistant",
                    "content": full_response
                })
            else:
                # add_message() handles both DB save and context list append
                self.after(0, lambda fr=full_response: self.add_message("assistant", fr))

            # Play TTS if enabled
            if self.auto_play_tts.get():
                self.after(100, lambda fr=full_response: self.play_tts(fr))
            
        except Exception as e:
            error_msg = f"Error: {str(e)}"
            # Remove the empty streaming widget if it exists, then show the error
            if streaming_widget and streaming_widget.winfo_exists():
                self.after(0, streaming_widget.destroy)
                if streaming_widget in self.message_widgets:
                    self.message_widgets.remove(streaming_widget)
            self.after(0, lambda msg=error_msg: self.add_message("assistant", msg))
            self.after(0, lambda msg=error_msg: self.update_status(f"Error: {msg}"))
        finally:
            self.is_generating = False
            # Clear streaming baseline cache
            if hasattr(self, '_stream_base_tokens'):
                del self._stream_base_tokens
            if hasattr(self, '_stream_base_cost'):
                del self._stream_base_cost
            self.after(0, self.hide_stop_button)
            self.after(0, lambda: self.update_status("Ready"))
    
    def _update_streaming_message(self, text_widget, new_content):
        """Update streaming message content with live token counting"""
        if not (text_widget and text_widget.winfo_exists()):
            return
        text_widget.configure(state="normal")
        text_widget.insert("end", new_content)
        text_widget.configure(state="disabled")

        # Update token count live (cache DB totals — avoid per-chunk queries)
        current_content = text_widget.get("1.0", "end-1c")
        tokens = self.count_tokens(current_content)
        cost = self.estimate_cost(tokens, "assistant")

        if not hasattr(self, '_stream_base_tokens'):
            self._stream_base_tokens = 0
            self._stream_base_cost = 0.0
            if self.current_conversation_id:
                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute(
                        "SELECT total_tokens, total_cost FROM conversations WHERE id = ?",
                        (self.current_conversation_id,),
                    )
                    result = cursor.fetchone()
                    conn.close()
                    if result:
                        self._stream_base_tokens, self._stream_base_cost = result
                except Exception:
                    pass

        self.info_label.configure(
            text=f"{self._stream_base_tokens + tokens:,} tokens • ${self._stream_base_cost + cost:.4f}"
        )

        # Auto-resize
        lines = current_content.count('\n') + 1
        height = min(max(lines * 25 + 20, 50), 500)
        text_widget.configure(height=height)

        # Scroll to bottom
        text_widget.see("end")
        self.messages_frame._parent_canvas.yview_moveto(1.0)
    
    def _finalize_streaming_message(self, msg_widget, full_content):
        """Finalize a streaming message with full content"""
        # Clear streaming baseline cache
        for attr in ('_stream_base_tokens', '_stream_base_cost'):
            if hasattr(self, attr):
                delattr(self, attr)

        # Save to database
        tokens = self.count_tokens(full_content)
        cost = self.estimate_cost(tokens, "assistant")
        
        if self.current_conversation_id:
            conn = get_db_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO messages (conversation_id, role, content, timestamp, tokens_used, cost)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (self.current_conversation_id, "assistant", full_content, 
                  datetime.now().isoformat(), tokens, cost))
            
            cursor.execute("""
                UPDATE conversations 
                SET last_active_at = ?, 
                    total_tokens = total_tokens + ?,
                    total_cost = total_cost + ?
                WHERE id = ?
            """, (datetime.now().isoformat(), tokens, cost, self.current_conversation_id))
            
            conn.commit()
            conn.close()
        
        # Add actions to the completed message
        if hasattr(msg_widget, 'content_container'):
            # Create actions frame
            actions_frame = ctk.CTkFrame(msg_widget.winfo_children()[0], fg_color="transparent")
            actions_frame.pack(fill="x", padx=(38, 20), pady=(8, 0))
            
            action_buttons = [
                ("🔀", "Fork conversation from here", lambda: self.fork_conversation_from_message(msg_widget)),
                ("🔄", "Regenerate", lambda: self.regenerate_message(msg_widget)),
                ("📋", "Copy", lambda: self.copy_message(full_content)),
                ("🔊", "Read aloud", lambda: self.play_tts(full_content)),
                ("🗑️", "Delete message", lambda: self.delete_single_message(msg_widget)),
            ]
            
            for icon, tooltip, command in action_buttons:
                btn = ctk.CTkButton(
                    actions_frame,
                    text=icon,
                    width=32,
                    height=32,
                    corner_radius=16,
                    fg_color="transparent",
                    hover_color=("gray85", "gray25") if icon != "🗑️" else ("#FF4444", "#CC0000"),
                    command=command
                )
                btn.pack(side="left", padx=(0, 4))
                self.create_tooltip(btn, tooltip)
        
        # Update displays
        self.update_token_display()
        self.update_cost_display(cost)
    
    # --- Helper Methods ---
    def count_tokens(self, text, model=None):
        """Accurate token counting using tiktoken"""
        if not model:
            model = self.selected_model.get()
        
        try:
            # Try to get encoding for specific model
            if "gpt-4" in model.lower():
                encoding = tiktoken.encoding_for_model("gpt-4")
            elif "gpt-3.5" in model.lower():
                encoding = tiktoken.encoding_for_model("gpt-3.5-turbo")
            elif "claude" in model.lower():
                # Claude uses similar tokenization to GPT models
                encoding = tiktoken.get_encoding("cl100k_base")
            else:
                # Default encoding for other models
                encoding = tiktoken.get_encoding("cl100k_base")
            
            return len(encoding.encode(text))
        except Exception as e:
            # Fallback to approximation if tiktoken fails
            print(f"Token counting error: {e}")
            return int(len(text) / 4)
    
    def estimate_cost(self, tokens, role, model=None):
        """Calculate cost based on model and token count"""
        if not model:
            model = self.selected_model.get()
        
        model_lower = model.lower()
        
        # Find the best matching cost key
        cost_key = None
        for key in API_COSTS.keys():
            if key in model_lower:
                cost_key = key
                break
        
        # If no exact match, use default
        if not cost_key:
            cost_key = "default"
        
        if cost_key in API_COSTS:
            rate = API_COSTS[cost_key]["input" if role == "user" else "output"]
        else:
            rate = 0.002
        
        return (tokens / 1000) * rate
    
    def get_context_messages(self):
        """Get messages with context limit applied"""
        context_limit = self.context_limit.get() if hasattr(self, 'context_limit') else "All Messages"
        
        if context_limit == "All Messages":
            return self.conversation_messages
        
        # Parse limit
        limit_map = {
            "Last 10 Messages": 10,
            "Last 50 Messages": 50,
            "Last 100 Messages": 100
        }
        
        limit = limit_map.get(context_limit, 50)
        
        # Always include system message if present
        system_msgs = [m for m in self.conversation_messages if m["role"] == "system"]
        other_msgs = [m for m in self.conversation_messages if m["role"] != "system"]
        
        # Take last N messages (must be even number for user/assistant pairs)
        if len(other_msgs) > limit:
            # Ensure we have complete pairs
            if limit % 2 == 1:
                limit += 1
            limited_msgs = other_msgs[-limit:]
        else:
            limited_msgs = other_msgs
        
        return system_msgs + limited_msgs
    
    def update_token_display(self):
        """Update token usage display"""
        if not self.current_conversation_id:
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT total_tokens, total_cost FROM conversations WHERE id = ?",
                      (self.current_conversation_id,))
        result = cursor.fetchone()
        conn.close()
        
        if result:
            total_tokens, total_cost = result
            self.info_label.configure(text=f"{total_tokens:,} tokens • ${total_cost:.4f}")
    
    def update_cost_display(self, cost):
        """Update cost displays"""
        self.total_session_cost += cost
        self.session_cost_label.configure(text=f"Session: ${self.total_session_cost:.4f}")
    
    def update_input_counter(self, event=None):
        """Update input counter with cost estimate"""
        if not hasattr(self, 'input_counter') or not hasattr(self, 'message_input'):
            return
            
        try:
            text = self.message_input.get("1.0", "end-1c").strip()
            
            chars = len(text)
            tokens = self.count_tokens(text) if text else 0
            
            # Estimate cost
            cost = self.estimate_cost(tokens, "user")
            
            self.input_counter.configure(text=f"{chars} chars | ~{tokens} tokens • ${cost:.4f}")
        except Exception:
            # Silently fail if widgets don't exist yet
            pass
    
    def update_status(self, message):
        """Update status bar"""
        self.status_text.configure(text=message)
    
    def show_stop_button(self):
        """Show stop button"""
        self.send_button.grid_forget()
        self.stop_button.grid(row=0, column=1, padx=(5, 15), pady=10)
    
    def hide_stop_button(self):
        """Hide stop button"""
        self.stop_button.grid_forget()
        self.send_button.grid(row=0, column=1, padx=(5, 15), pady=10)
    
    def stop_generation(self):
        """Stop response generation"""
        self.is_generating = False
        self.update_status("Generation stopped")
    
    def schedule_draft_save(self):
        """Schedule draft save with debouncing"""
        if self.draft_save_timer:
            self.after_cancel(self.draft_save_timer)
        self.draft_save_timer = self.after(1000, self.save_draft)  # Save after 1 second of inactivity
    
    def save_draft(self):
        """Save current input as draft"""
        if not self.current_conversation_id:
            return
        
        content = self.message_input.get("1.0", "end-1c").strip()
        
        if not content:
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO drafts (conversation_id, content, timestamp)
            VALUES (?, ?, ?)
        """, (self.current_conversation_id, content, datetime.now().isoformat()))
        conn.commit()
        conn.close()
    
    def delete_single_message(self, message_widget):
        """Delete a single message"""
        if messagebox.askyesno("Delete Message", "Delete this message?"):
            index = self.message_widgets.index(message_widget)
            
            if self.current_conversation_id:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    DELETE FROM messages 
                    WHERE conversation_id = ? 
                    AND rowid IN (
                        SELECT rowid FROM messages 
                        WHERE conversation_id = ? 
                        ORDER BY timestamp 
                        LIMIT 1 OFFSET ?
                    )
                """, (self.current_conversation_id, self.current_conversation_id, index))
                conn.commit()
                conn.close()
            
            message_widget.destroy()
            self.message_widgets.remove(message_widget)
            
            # Remove from conversation messages
            if index < len(self.conversation_messages):
                self.conversation_messages.pop(index)
            
            self.update_token_display()
    
    def attach_file(self):
        """Attach a file to the message"""
        filetypes = [
            ("Images", "*.png *.jpg *.jpeg *.gif *.bmp"),
            ("Documents", "*.pdf *.txt *.md *.doc *.docx"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if not filename:
            return
        
        # Read file
        try:
            with open(filename, 'rb') as f:
                data = f.read()
            
            # Get file info
            file_size = len(data)
            file_name = os.path.basename(filename)
            file_type = self._get_mime_type(filename)
            
            # Encode to base64
            encoded_data = base64.b64encode(data).decode('utf-8')
            
            # Add to attachments
            attachment = {
                "name": file_name,
                "type": file_type,
                "size": file_size,
                "data": encoded_data
            }
            self.attached_files.append(attachment)
            
            # Display attachment
            self.show_attachment(attachment)
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to attach file: {str(e)}")
    
    def _get_mime_type(self, filename):
        """Get MIME type from filename"""
        ext = os.path.splitext(filename)[1].lower()
        mime_types = {
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.gif': 'image/gif',
            '.bmp': 'image/bmp',
            '.pdf': 'application/pdf',
            '.txt': 'text/plain',
            '.md': 'text/markdown',
            '.doc': 'application/msword',
            '.docx': 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
        }
        return mime_types.get(ext, 'application/octet-stream')
    
    def show_attachment(self, attachment):
        """Show attachment in UI"""
        att_frame = ctk.CTkFrame(self.attachments_frame, corner_radius=10)
        att_frame.pack(side="left", padx=5, pady=5)
        
        # Icon based on type
        if attachment["type"].startswith("image/"):
            icon = "🖼"
        elif attachment["type"] == "application/pdf":
            icon = "📄"
        else:
            icon = "📎"
        
        # Attachment label
        size_kb = attachment["size"] / 1024
        att_label = ctk.CTkLabel(
            att_frame,
            text=f"{icon} {attachment['name']} ({size_kb:.1f}KB)",
            font=ctk.CTkFont(size=FONT_SIZES["small"])
        )
        att_label.pack(side="left", padx=10, pady=5)
        
        # Remove button
        remove_btn = ctk.CTkButton(
            att_frame,
            text="×",
            width=20,
            height=20,
            corner_radius=10,
            fg_color="#FF4444",
            hover_color="#FF0000",
            font=ctk.CTkFont(size=16),
            command=lambda: self.remove_attachment(attachment, att_frame)
        )
        remove_btn.pack(side="left", padx=(0, 5))
    
    def remove_attachment(self, attachment, frame):
        """Remove attachment"""
        self.attached_files.remove(attachment)
        frame.destroy()
    
    def clear_attachments(self):
        """Clear all attachments"""
        self.attached_files.clear()
        for widget in self.attachments_frame.winfo_children():
            widget.destroy()
    
    def show_export_menu(self):
        """Show export menu"""
        menu = tkMenu(self, tearoff=0)
        menu.add_command(label="Export Current Chat as Markdown", 
                        command=lambda: self.export_conversation("markdown"))
        menu.add_command(label="Export Current Chat as HTML", 
                        command=lambda: self.export_conversation("html"))
        menu.add_command(label="Export Current Chat as JSON", 
                        command=lambda: self.export_conversation("json"))
        menu.add_separator()
        menu.add_command(label="Export All Chats", command=self.export_all_conversations)
        menu.post(self.winfo_pointerx(), self.winfo_pointery())
    
    def export_conversation(self, format="markdown"):
        """Export current conversation"""
        if not self.current_conversation_id:
            messagebox.showwarning("No Conversation", "No conversation to export")
            return
        
        # Get conversation data
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT title FROM conversations WHERE id = ?",
                      (self.current_conversation_id,))
        title = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT role, content, timestamp, attachments
            FROM messages 
            WHERE conversation_id = ? 
            ORDER BY timestamp
        """, (self.current_conversation_id,))
        messages = cursor.fetchall()
        conn.close()
        
        # Export based on format
        if format == "markdown":
            ext = ".md"
            content = f"# {title}\n\n"
            for role, msg_content, timestamp, attachments_json in messages:
                content += f"## {role.title()} - {timestamp}\n\n"
                
                # Add attachments info
                if attachments_json:
                    attachments = json.loads(attachments_json)
                    if attachments:
                        content += "**Attachments:**\n"
                        for att in attachments:
                            content += f"- {att['name']} ({att['type']}, {att['size']/1024:.1f}KB)\n"
                        content += "\n"
                
                content += f"{msg_content}\n\n"
        
        elif format == "html":
            import html as html_module
            ext = ".html"
            safe_title = html_module.escape(title)
            content = f"""<!DOCTYPE html>
<html>
<head>
    <title>{safe_title}</title>
    <meta charset="utf-8">
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px; }}
        .message {{ margin: 20px 0; padding: 10px; border-radius: 10px; }}
        .user {{ background-color: #007AFF; color: white; text-align: right; }}
        .assistant {{ background-color: #f0f0f0; }}
        .attachments {{ font-size: 0.9em; color: #666; margin-top: 5px; }}
    </style>
</head>
<body>
    <h1>{safe_title}</h1>
"""
            for role, msg_content, timestamp, attachments_json in messages:
                safe_role = html_module.escape(role)
                safe_timestamp = html_module.escape(str(timestamp))
                safe_content = html_module.escape(msg_content).replace("\n", "<br>")
                content += f'    <div class="message {safe_role}">\n'
                content += f'        <strong>{safe_role.title()}</strong> - {safe_timestamp}<br>\n'

                # Add attachments info
                if attachments_json:
                    attachments = json.loads(attachments_json)
                    if attachments:
                        content += '        <div class="attachments">Attachments: '
                        content += ', '.join([html_module.escape(att['name']) for att in attachments])
                        content += '</div>\n'

                content += f'        {safe_content}\n'
                content += f'    </div>\n'
            content += "</body>\n</html>"
        
        elif format == "json":
            ext = ".json"
            export_data = {
                "title": title,
                "messages": []
            }
            for role, content, timestamp, attachments_json in messages:
                msg_data = {"role": role, "content": content, "timestamp": timestamp}
                if attachments_json:
                    msg_data["attachments"] = json.loads(attachments_json)
                export_data["messages"].append(msg_data)
            content = json.dumps(export_data, indent=2)
        
        # Save file
        filename = filedialog.asksaveasfilename(
            defaultextension=ext,
            filetypes=[(f"{format.upper()} files", f"*{ext}"), ("All files", "*.*")],
            initialfile=f"{title}{ext}"
        )
        
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            self.update_status(f"Exported to {filename}")
    
    def export_all_conversations(self):
        """Export all conversations"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile="lightchat_export.json"
        )
        
        if not filename:
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, title, created_at, system_prompt FROM conversations")
        conversations = cursor.fetchall()
        
        export_data = []
        for conv_id, title, created_at, system_prompt in conversations:
            cursor.execute("""
                SELECT role, content, timestamp 
                FROM messages 
                WHERE conversation_id = ? 
                ORDER BY timestamp
            """, (conv_id,))
            messages = cursor.fetchall()
            
            export_data.append({
                "title": title,
                "created_at": created_at,
                "system_prompt": system_prompt,
                "messages": [{"role": r, "content": c, "timestamp": t} 
                           for r, c, t in messages]
            })
        
        conn.close()
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2)
        
        self.update_status(f"Exported {len(export_data)} conversations")
    
    def import_conversations(self):
        """Import conversations from file"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            imported_count = 0
            for conv in import_data:
                cursor.execute("""
                    INSERT INTO conversations (title, created_at, last_active_at, system_prompt)
                    VALUES (?, ?, ?, ?)
                """, (conv["title"], conv.get("created_at", datetime.now().isoformat()),
                     datetime.now().isoformat(), conv.get("system_prompt", "")))
                
                conv_id = cursor.lastrowid
                
                for msg in conv.get("messages", []):
                    cursor.execute("""
                        INSERT INTO messages (conversation_id, role, content, timestamp)
                        VALUES (?, ?, ?, ?)
                    """, (conv_id, msg["role"], msg["content"], 
                         msg.get("timestamp", datetime.now().isoformat())))
                
                imported_count += 1
            
            conn.commit()
            conn.close()
            
            self.load_conversations()
            self.update_status(f"Imported {imported_count} conversations")
            
        except Exception as e:
            messagebox.showerror("Import Error", f"Failed to import: {str(e)}")
    
    def import_chatgpt(self):
        """Import from ChatGPT export format"""
        messagebox.showinfo("Import ChatGPT", "Select the conversations.json file from your ChatGPT export")
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if not filename:
            return
        
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                chatgpt_data = json.load(f)
            
            conn = get_db_connection()
            cursor = conn.cursor()
            
            imported_count = 0
            
            # ChatGPT export format varies, try to handle common structures
            conversations = chatgpt_data if isinstance(chatgpt_data, list) else chatgpt_data.get("conversations", [])
            
            for conv in conversations:
                title = conv.get("title", "Imported Chat")
                created_at = datetime.fromtimestamp(conv.get("create_time", time.time())).isoformat()
                
                cursor.execute("""
                    INSERT INTO conversations (title, created_at, last_active_at, system_prompt)
                    VALUES (?, ?, ?, ?)
                """, (title, created_at, datetime.now().isoformat(), ""))
                
                conv_id = cursor.lastrowid
                
                # Extract messages
                mapping = conv.get("mapping", {})
                messages = []
                
                for node_id, node in mapping.items():
                    message = node.get("message")
                    if message and message.get("content"):
                        content = message["content"]
                        if isinstance(content, dict) and "parts" in content:
                            text = " ".join(content["parts"])
                        else:
                            text = str(content)
                        
                        role = message["author"]["role"]
                        if role == "system":
                            continue
                        
                        messages.append({
                            "role": "user" if role == "user" else "assistant",
                            "content": text,
                            "timestamp": datetime.fromtimestamp(message.get("create_time", time.time())).isoformat()
                        })
                
                # Sort messages by timestamp
                messages.sort(key=lambda x: x["timestamp"])
                
                # Insert messages
                for msg in messages:
                    cursor.execute("""
                        INSERT INTO messages (conversation_id, role, content, timestamp)
                        VALUES (?, ?, ?, ?)
                    """, (conv_id, msg["role"], msg["content"], msg["timestamp"]))
                
                imported_count += 1
            
            conn.commit()
            conn.close()
            
            self.load_conversations()
            self.update_status(f"Imported {imported_count} conversations from ChatGPT")
            
        except Exception as e:
            messagebox.showerror("Import Error", f"Failed to import ChatGPT data: {str(e)}")
    
    def regenerate_message(self, message_widget):
        """Regenerate the assistant message"""
        if self.is_generating:
            return
        
        # Find the index of this message
        try:
            index = self.message_widgets.index(message_widget)
        except ValueError:
            return
        
        # Find the last user message before this one
        last_user_message = None
        for i in range(index - 1, -1, -1):
            if i < len(self.conversation_messages) and self.conversation_messages[i]["role"] == "user":
                last_user_message = self.conversation_messages[i]["content"]
                break
        
        if not last_user_message:
            return
        
        # Remove the assistant message widget
        message_widget.destroy()
        self.message_widgets.remove(message_widget)
        
        # Remove from conversation messages
        if index < len(self.conversation_messages):
            self.conversation_messages.pop(index)
        
        # Delete from database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            DELETE FROM messages 
            WHERE conversation_id = ? AND role = 'assistant'
            AND timestamp = (
                SELECT MAX(timestamp) FROM messages 
                WHERE conversation_id = ? AND role = 'assistant'
            )
        """, (self.current_conversation_id, self.current_conversation_id))
        conn.commit()
        conn.close()
        
        # Generate new response
        self.generate_response(last_user_message)
    
    def regenerate_last_message(self):
        """Regenerate the last assistant message"""
        # Find the last assistant message widget
        for widget in reversed(self.message_widgets):
            if hasattr(widget, 'message_role') and widget.message_role == "assistant":
                self.regenerate_message(widget)
                break
    
    def edit_message(self, msg_container):
        """Edit a message inline"""
        # This would allow inline editing - for now just a placeholder
        messagebox.showinfo("Edit", "Edit functionality coming soon!")
    
    def edit_last_message(self):
        """Edit the last user message"""
        # Find the last user message
        for i in range(len(self.conversation_messages) - 1, -1, -1):
            if self.conversation_messages[i]["role"] == "user":
                # Put message back in input
                self.message_input.delete("1.0", "end")
                self.message_input.insert("1.0", self.conversation_messages[i]["content"])
                
                # Remove the message and any assistant responses after it
                for j in range(len(self.message_widgets) - 1, i - 1, -1):
                    if j < len(self.message_widgets):
                        self.message_widgets[j].destroy()
                        self.message_widgets.pop(j)
                
                # Remove from conversation messages
                self.conversation_messages = self.conversation_messages[:i]
                
                # Remove from database
                if self.current_conversation_id:
                    conn = get_db_connection()
                    cursor = conn.cursor()
                    cursor.execute("""
                        DELETE FROM messages 
                        WHERE conversation_id = ? 
                        AND timestamp >= (
                            SELECT timestamp FROM messages 
                            WHERE conversation_id = ? 
                            ORDER BY timestamp 
                            LIMIT 1 OFFSET ?
                        )
                    """, (self.current_conversation_id, self.current_conversation_id, i))
                    conn.commit()
                    conn.close()
                
                self.update_token_display()
                self.message_input.focus_set()
                break
    
    def copy_message(self, content):
        """Copy message to clipboard"""
        self.clipboard_clear()
        self.clipboard_append(content)
        self.update()
        self.update_status("Message copied to clipboard")
    
    def copy_last_response(self):
        """Copy the last assistant response"""
        for i in range(len(self.conversation_messages) - 1, -1, -1):
            if self.conversation_messages[i]["role"] == "assistant":
                self.copy_message(self.conversation_messages[i]["content"])
                break
    
    def copy_and_close(self):
        """Copy last response and close window"""
        self.copy_last_response()
        self.close_window()
    
    def show_message_cost(self, msg_container, cost, tokens):
        """Show detailed cost breakdown for a message"""
        if hasattr(msg_container, 'message_content'):
            content = msg_container.message_content
            
            cost_info = f"Tokens: {tokens:,}\nCost: ${cost:.6f}\nModel: {self.selected_model.get()}"
            messagebox.showinfo("Message Cost", cost_info)
    
    
    def show_more_options(self, msg_container, content):
        """Show additional options menu for a message"""
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Edit", command=lambda: self.edit_message(msg_container))
        menu.add_command(label="Delete", command=lambda: self.delete_single_message(msg_container))
        menu.add_separator()
        menu.add_command(label="Copy as Markdown", command=lambda: self.copy_as_markdown(content))
        menu.add_command(label="Save to File", command=lambda: self.save_message_to_file(content))
        
        # Get the button that was clicked
        x = self.winfo_pointerx()
        y = self.winfo_pointery()
        menu.post(x, y)
    
    def copy_as_markdown(self, content):
        """Copy message as markdown"""
        self.clipboard_clear()
        self.clipboard_append(content)
        self.update()
        self.update_status("Message copied as markdown")
    
    def save_message_to_file(self, content):
        """Save a single message to file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".md",
            filetypes=[("Markdown files", "*.md"), ("Text files", "*.txt"), ("All files", "*.*")],
            initialfile="message.md"
        )
        
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            self.update_status(f"Message saved to {filename}")
    
    def fork_conversation_from_message(self, message_widget):
        """Fork the conversation from a specific message"""
        try:
            # Find the index of this message
            index = self.message_widgets.index(message_widget)
            
            # Create a new conversation
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # Get current conversation details
            cursor.execute("SELECT title, system_prompt FROM conversations WHERE id = ?", 
                          (self.current_conversation_id,))
            result = cursor.fetchone()
            if not result:
                conn.close()
                return
            
            current_title, system_prompt = result
            
            # Create new forked conversation
            now = datetime.now().isoformat()
            fork_title = f"{current_title} (Fork {datetime.now().strftime('%H:%M')})"
            
            cursor.execute("""
                INSERT INTO conversations (title, created_at, last_active_at, system_prompt)
                VALUES (?, ?, ?, ?)
            """, (fork_title, now, now, system_prompt))
            new_conv_id = cursor.lastrowid
            
            # Copy messages up to and including the selected message
            cursor.execute("""
                SELECT role, content, tokens_used, cost, attachments
                FROM messages 
                WHERE conversation_id = ? 
                ORDER BY timestamp
                LIMIT ?
            """, (self.current_conversation_id, index + 1))
            
            messages_to_copy = cursor.fetchall()
            
            for role, content, tokens, cost, attachments in messages_to_copy:
                cursor.execute("""
                    INSERT INTO messages (conversation_id, role, content, timestamp, tokens_used, cost, attachments)
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (new_conv_id, role, content, now, tokens, cost, attachments))
            
            conn.commit()
            conn.close()
            
            # Load the new forked conversation
            self.load_conversations()
            self.load_conversation(new_conv_id)
            
            self.update_status(f"Forked conversation from message")
            
        except Exception as e:
            messagebox.showerror("Fork Error", f"Failed to fork conversation: {str(e)}")
    
    def search_in_chat(self):
        """Search within current conversation"""
        if not self.current_conversation_id:
            messagebox.showinfo("No Conversation", "Please select a conversation first")
            return
        
        dialog = ctk.CTkToplevel(self)
        dialog.title("Search in Chat")
        dialog.geometry("400x150")
        dialog.transient(self)
        dialog.grab_set()
        
        ctk.CTkLabel(
            dialog,
            text="Search for:",
            font=ctk.CTkFont(size=FONT_SIZES["normal"])
        ).pack(pady=10)
        
        search_var = tk.StringVar()
        search_entry = ctk.CTkEntry(
            dialog,
            textvariable=search_var,
            corner_radius=10
        )
        search_entry.pack(pady=10, padx=20, fill="x")
        search_entry.focus_set()
        
        def do_search():
            search_term = search_var.get()
            if search_term:
                self.highlight_search_results(search_term)
            dialog.destroy()
        
        search_entry.bind("<Return>", lambda e: do_search())
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="Search",
            command=do_search,
            corner_radius=8
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            corner_radius=8,
            fg_color=("gray70", "gray30")
        ).pack(side="left", padx=5)
    
    def search_all_chats(self):
        """Search across all conversations"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Search All Chats")
        dialog.geometry("600x400")
        dialog.transient(self)
        dialog.grab_set()
        
        # Search input
        search_frame = ctk.CTkFrame(dialog)
        search_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            search_frame,
            text="Search for:",
            font=ctk.CTkFont(size=FONT_SIZES["normal"])
        ).pack(side="left", padx=(0, 10))
        
        search_var = tk.StringVar()
        search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=search_var,
            corner_radius=10,
            width=300
        )
        search_entry.pack(side="left", fill="x", expand=True)
        search_entry.focus_set()
        
        # Results frame
        results_frame = ctk.CTkScrollableFrame(dialog)
        results_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        def do_search(*args):
            search_term = search_var.get().lower()
            if not search_term:
                return
            
            # Clear previous results
            for widget in results_frame.winfo_children():
                widget.destroy()
            
            # Search in database
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT DISTINCT c.id, c.title, m.content
                FROM conversations c
                JOIN messages m ON c.id = m.conversation_id
                WHERE LOWER(m.content) LIKE ?
                ORDER BY c.last_active_at DESC
            """, (f"%{search_term}%",))
            results = cursor.fetchall()
            conn.close()
            
            if not results:
                ctk.CTkLabel(
                    results_frame,
                    text="No results found",
                    font=ctk.CTkFont(size=FONT_SIZES["normal"]),
                    text_color=("gray60", "gray40")
                ).pack(pady=20)
            else:
                for conv_id, title, content in results:
                    result_frame = ctk.CTkFrame(results_frame, corner_radius=10)
                    result_frame.pack(fill="x", pady=5)
                    
                    # Title
                    title_btn = ctk.CTkButton(
                        result_frame,
                        text=title,
                        font=ctk.CTkFont(size=FONT_SIZES["normal"], weight="bold"),
                        anchor="w",
                        fg_color="transparent",
                        hover_color=("gray80", "gray30"),
                        command=lambda cid=conv_id: (self.load_conversation(cid), dialog.destroy())
                    )
                    title_btn.pack(fill="x", padx=10, pady=(10, 5))
                    
                    # Content preview
                    preview_start = max(0, content.lower().find(search_term) - 50)
                    preview_end = min(len(content), preview_start + 150)
                    preview = content[preview_start:preview_end]
                    if preview_start > 0:
                        preview = "..." + preview
                    if preview_end < len(content):
                        preview = preview + "..."
                    
                    preview_label = ctk.CTkLabel(
                        result_frame,
                        text=preview,
                        font=ctk.CTkFont(size=FONT_SIZES["small"]),
                        text_color=("gray60", "gray40"),
                        wraplength=500,
                        justify="left",
                        anchor="w"
                    )
                    preview_label.pack(fill="x", padx=20, pady=(0, 10))
            
            self.update_status(f"Found {len(results)} results")
        
        search_var.trace("w", do_search)
        
        # Search button
        ctk.CTkButton(
            search_frame,
            text="Search",
            command=do_search,
            corner_radius=8,
            width=80
        ).pack(side="left", padx=(10, 0))
    
    def toggle_settings_panel(self):
        """Toggle settings panel visibility"""
        if self.settings_visible.get():
            if not self.right_panel_visible.get():
                self.toggle_right_panel()
        else:
            if self.right_panel_visible.get():
                self.toggle_right_panel()
    
    def configure_api_keys(self):
        """Configure API keys"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("API Keys Configuration")
        dialog.geometry("600x700")
        dialog.transient(self)
        dialog.grab_set()
        
        # Scrollable frame
        scroll_frame = ctk.CTkScrollableFrame(dialog)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(
            scroll_frame,
            text="API Keys Configuration",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(pady=(0, 20))
        
        providers = [
            ("OpenAI", "openai", "Required for GPT models", "https://platform.openai.com/api-keys"),
            ("Anthropic", "anthropic", "Required for Claude models", "https://console.anthropic.com/"),
            ("Google", "google", "Required for Gemini models", "https://makersuite.google.com/app/apikey"),
            ("Groq", "groq", "Required for Groq models", "https://console.groq.com/keys"),
            ("z.ai", "zai", "Required for GLM models", "https://z.ai/manage-apikey/apikey-list"),
            ("OpenRouter", "openrouter", "Access to multiple models", "https://openrouter.ai/keys"),
            ("Together.ai", "together", "Required for Together models", "https://api.together.xyz/settings/api-keys"),
            ("Mistral", "mistral", "Required for Mistral models", "https://console.mistral.ai/api-keys"),
            ("Perplexity", "perplexity", "Required for Perplexity models", "https://www.perplexity.ai/settings/api"),
            ("xAI", "xai", "Required for Grok models", "https://console.x.ai/"),
            ("DeepSeek", "deepseek", "Required for DeepSeek models", "https://platform.deepseek.com/api_keys"),
            ("ElevenLabs", "elevenlabs", "For voice synthesis", "https://elevenlabs.io/api")
        ]
        
        entries = {}
        for name, key, desc, url in providers:
            frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
            frame.pack(fill="x", pady=10)
            
            # Header with name and link
            header_frame = ctk.CTkFrame(frame, fg_color="transparent")
            header_frame.pack(fill="x")
            
            ctk.CTkLabel(
                header_frame,
                text=f"{name}:",
                font=ctk.CTkFont(size=FONT_SIZES["normal"], weight="bold")
            ).pack(side="left")
            
            if url:
                link_btn = ctk.CTkButton(
                    header_frame,
                    text="Get API Key →",
                    font=ctk.CTkFont(size=FONT_SIZES["small"], underline=True),
                    fg_color="transparent",
                    hover_color=("gray80", "gray30"),
                    height=20,
                    command=lambda u=url: webbrowser.open(u)
                )
                link_btn.pack(side="left", padx=(10, 0))
            
            ctk.CTkLabel(
                frame,
                text=desc,
                font=ctk.CTkFont(size=FONT_SIZES["small"]),
                text_color=("gray60", "gray40")
            ).pack(anchor="w")
            
            entry = ctk.CTkEntry(
                frame,
                show="*",
                corner_radius=10
            )
            entry.pack(fill="x", pady=5)
            entry.insert(0, self.api_keys.get(key, ""))
            entries[key] = entry
            
            # Show/hide button
            show_var = tk.BooleanVar()
            ctk.CTkCheckBox(
                frame,
                text="Show",
                variable=show_var,
                command=lambda e=entry, v=show_var: e.configure(show="" if v.get() else "*")
            ).pack(anchor="e")
        
        # Save button
        def save_keys():
            invalid_keys = []
            
            for key, entry in entries.items():
                value = entry.get().strip()
                if value:  # Only validate non-empty keys
                    # Map key name to provider name
                    provider_map = {
                        "openai": "OpenAI",
                        "anthropic": "Anthropic",
                        "google": "Google Gemini",
                        "groq": "Groq",
                        "openrouter": "OpenRouter",
                        "together": "Together.ai",
                        "mistral": "Mistral",
                        "perplexity": "Perplexity",
                        "xai": "xAI",
                        "deepseek": "DeepSeek",
                        "elevenlabs": "ElevenLabs"
                    }
                    
                    provider_name = provider_map.get(key, key)
                    
                    # Skip validation for non-LLM providers
                    if key not in ["elevenlabs"]:
                        valid, msg = self.validate_api_key(provider_name, value)
                        if not valid:
                            invalid_keys.append(f"{provider_name}: {msg}")
                
                self.api_keys[key] = value
                self.config[f"{key}_api_key"] = value
            
            # Warn about invalid keys
            if invalid_keys:
                message = "The following API keys appear to be invalid:\n\n"
                message += "\n".join(invalid_keys)
                message += "\n\nSave anyway?"
                
                if not messagebox.askyesno("Invalid API Keys", message):
                    return
            
            save_config(self.config)
            self.load_models()
            dialog.destroy()
            self.update_status("API keys saved and validated")
        
        ctk.CTkButton(
            scroll_frame,
            text="Save",
            command=save_keys,
            corner_radius=8
        ).pack(pady=20)
    
    def configure_tts(self):
        """Configure TTS settings"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("TTS Configuration")
        dialog.geometry("500x600")
        dialog.transient(self)
        dialog.grab_set()
        
        # Scrollable content
        content_frame = ctk.CTkScrollableFrame(dialog)
        content_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Title
        ctk.CTkLabel(
            content_frame,
            text="Text-to-Speech Configuration",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(pady=(0, 20))
        
        # Provider selection
        provider_frame = ctk.CTkFrame(content_frame)
        provider_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            provider_frame,
            text="TTS Provider",
            font=ctk.CTkFont(size=FONT_SIZES["normal"], weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        providers = ["None", "OpenAI", "ElevenLabs", "macOS"]
        
        for provider in providers:
            ctk.CTkRadioButton(
                provider_frame,
                text=provider,
                variable=self.tts_provider,
                value=provider,
                command=lambda: self.update_tts_options(content_frame)
            ).pack(anchor="w", padx=20, pady=2)
        
        # Provider-specific options
        self.tts_options_frame = ctk.CTkFrame(content_frame)
        self.tts_options_frame.pack(fill="both", expand=True, pady=20)
        
        # Auto-play option
        auto_frame = ctk.CTkFrame(content_frame, fg_color="transparent")
        auto_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(
            auto_frame,
            text="Auto-play responses:"
        ).pack(side="left")
        
        ctk.CTkSwitch(
            auto_frame,
            variable=self.auto_play_tts
        ).pack(side="right")
        
        # Test Voice button
        ctk.CTkButton(
            content_frame,
            text="Test Voice",
            corner_radius=8,
            command=lambda: self.test_tts_voice("Hello! This is a test of the text-to-speech system.")
        ).pack(pady=10)
        
        # Save button
        def save_tts():
            self.config["tts_provider"] = self.tts_provider.get()
            self.config["auto_play_tts"] = self.auto_play_tts.get()
            
            if self.tts_provider.get() == "macOS":
                self.config["macos_voice"] = self.macos_voice.get()
            elif self.tts_provider.get() == "ElevenLabs":
                self.config["elevenlabs_voice_id"] = self.elevenlabs_voice.get()
            elif self.tts_provider.get() == "OpenAI":
                self.config["openai_tts_voice"] = self.openai_tts_voice.get()
                self.config["openai_tts_model"] = self.openai_tts_model.get()
            
            save_config(self.config)
            dialog.destroy()
            self.update_status("TTS settings saved")
        
        ctk.CTkButton(
            content_frame,
            text="Save",
            command=save_tts,
            corner_radius=8
        ).pack(pady=20)
        
        # Initialize options
        self.update_tts_options(content_frame)
    
    def update_tts_options(self, parent):
        """Update TTS provider-specific options"""
        # Clear existing options
        for widget in self.tts_options_frame.winfo_children():
            widget.destroy()
        
        provider = self.tts_provider.get()
        
        if provider == "macOS":
            # macOS voices
            ctk.CTkLabel(
                self.tts_options_frame,
                text="Voice:",
                font=ctk.CTkFont(size=FONT_SIZES["normal"], weight="bold")
            ).pack(anchor="w")
            
            voices = get_macos_voices()
            
            # Add search box first
            search_var = tk.StringVar()
            search_entry = ctk.CTkEntry(
                self.tts_options_frame,
                placeholder_text="Search voices...",
                textvariable=search_var
            )
            search_entry.pack(fill="x", pady=(0, 5))
            
            # Use standard tkinter Listbox which can handle hundreds of items
            listbox_frame = ctk.CTkFrame(self.tts_options_frame)
            listbox_frame.pack(fill="both", expand=True, pady=5)
            
            # Create scrollbar
            scrollbar = tk.Scrollbar(listbox_frame)
            scrollbar.pack(side="right", fill="y")
            
            # Create listbox with dark theme colors
            voice_listbox = tk.Listbox(
                listbox_frame,
                yscrollcommand=scrollbar.set,
                height=15,
                bg="#2b2b2b",
                fg="white",
                selectbackground="#1f538d",
                selectforeground="white",
                font=("Helvetica", 12),
                borderwidth=0,
                highlightthickness=0
            )
            voice_listbox.pack(side="left", fill="both", expand=True)
            scrollbar.config(command=voice_listbox.yview)
            
            # Function to filter voices
            def update_voice_list(*args):
                voice_listbox.delete(0, tk.END)
                search_term = search_var.get().lower()
                filtered_voices = [v for v in voices if search_term in v.lower()]
                for voice in filtered_voices:
                    voice_listbox.insert(tk.END, voice)
                
                # Restore selection if current voice is in filtered list
                current_voice = self.macos_voice.get()
                if current_voice in filtered_voices:
                    index = filtered_voices.index(current_voice)
                    voice_listbox.selection_set(index)
                    voice_listbox.see(index)
            
            search_var.trace("w", update_voice_list)
            
            # Add all voices initially
            for voice in voices:
                voice_listbox.insert(tk.END, voice)
            
            # Set current selection
            current_voice = self.macos_voice.get()
            if current_voice in voices:
                index = voices.index(current_voice)
                voice_listbox.selection_set(index)
                voice_listbox.see(index)
            
            # Handle selection
            def on_select(event):
                selection = voice_listbox.curselection()
                if selection:
                    selected_voice = voice_listbox.get(selection[0])
                    self.macos_voice.set(selected_voice)
            
            voice_listbox.bind('<<ListboxSelect>>', on_select)
            
            # Add test button
            test_button = ctk.CTkButton(
                self.tts_options_frame,
                text="Test Voice",
                command=lambda: self.test_tts_voice("You are testing the macOS voice feature in LightCHAT."),
                height=32
            )
            test_button.pack(fill="x", pady=(10, 0))
            
        elif provider == "ElevenLabs":
            # ElevenLabs voices
            ctk.CTkLabel(
                self.tts_options_frame,
                text="Voice:"
            ).pack(anchor="w")
            
            if self.api_keys.get("elevenlabs"):
                voices = get_elevenlabs_voices(self.api_keys["elevenlabs"])
                if voices:
                    voice_frame = ctk.CTkScrollableFrame(self.tts_options_frame, height=200)
                    voice_frame.pack(fill="both", expand=True, pady=5)
                    
                    for voice_id, voice_name in voices:
                        ctk.CTkRadioButton(
                            voice_frame,
                            text=voice_name,
                            variable=self.elevenlabs_voice,
                            value=voice_id
                        ).pack(anchor="w")
                else:
                    ctk.CTkLabel(
                        self.tts_options_frame,
                        text="No voices found. Check API key.",
                        text_color="#FF4444"
                    ).pack()
            else:
                ctk.CTkLabel(
                    self.tts_options_frame,
                    text="ElevenLabs API key required",
                    text_color="#FFA500"
                ).pack()
            
        elif provider == "OpenAI":
            # OpenAI TTS options
            ctk.CTkLabel(
                self.tts_options_frame,
                text="Model:"
            ).pack(anchor="w")
            
            models = ["tts-1", "tts-1-hd"]
            model_menu = ctk.CTkComboBox(
                self.tts_options_frame,
                values=models,
                variable=self.openai_tts_model,
                corner_radius=10
            )
            model_menu.pack(fill="x", pady=5)
            
            ctk.CTkLabel(
                self.tts_options_frame,
                text="Voice:"
            ).pack(anchor="w", pady=(10, 0))
            
            voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
            voice_menu = ctk.CTkComboBox(
                self.tts_options_frame,
                values=voices,
                variable=self.openai_tts_voice,
                corner_radius=10
            )
            voice_menu.pack(fill="x", pady=5)
    
    def test_tts_voice(self, text):
        """Test TTS voice with sample text"""
        self.play_tts(text)
    
    def configure_voice_input(self):
        """Configure voice input settings"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Voice Input Configuration")
        dialog.geometry("500x400")
        dialog.transient(self)
        dialog.grab_set()
        
        # Title
        ctk.CTkLabel(
            dialog,
            text="Voice Input Configuration",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(pady=20)
        
        # Enable voice input
        enable_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        enable_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            enable_frame,
            text="Enable voice input:"
        ).pack(side="left")
        
        ctk.CTkSwitch(
            enable_frame,
            variable=self.enable_voice_input
        ).pack(side="right")
        
        # Whisper model
        model_frame = ctk.CTkFrame(dialog)
        model_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            model_frame,
            text="Whisper Model",
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=10, pady=5)
        
        models = ["tiny", "base", "small", "medium", "large"]
        for model in models:
            ctk.CTkRadioButton(
                model_frame,
                text=model.capitalize(),
                variable=self.whisper_model,
                value=model
            ).pack(anchor="w", padx=20, pady=2)
        
        # Language
        lang_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        lang_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(
            lang_frame,
            text="Language:"
        ).pack(side="left")
        
        languages = ["en", "es", "fr", "de", "it", "pt", "ru", "ja", "ko", "zh"]
        lang_menu = ctk.CTkComboBox(
            lang_frame,
            values=languages,
            variable=self.whisper_language,
            width=100,
            corner_radius=10
        )
        lang_menu.pack(side="left", padx=10)
        
        # Info
        info_text = ctk.CTkTextbox(
            dialog,
            height=80,
            corner_radius=10,
            font=ctk.CTkFont(size=FONT_SIZES["small"])
        )
        info_text.pack(fill="x", padx=20, pady=20)
        info_text.insert("1.0", """Voice input uses OpenAI's Whisper model for speech recognition.
Larger models are more accurate but slower.
The first time you use voice input, the model will be downloaded.""")
        info_text.configure(state="disabled")
        
        # Save button
        def save_voice_settings():
            self.config["enable_voice_input"] = self.enable_voice_input.get()
            self.config["whisper_model"] = self.whisper_model.get()
            self.config["whisper_language"] = self.whisper_language.get()
            save_config(self.config)
            
            if self.enable_voice_input.get():
                self.init_whisper()
            
            dialog.destroy()
            self.update_status("Voice input settings saved")
        
        ctk.CTkButton(
            dialog,
            text="Save",
            command=save_voice_settings,
            corner_radius=8
        ).pack(pady=20)
    
    def init_whisper(self):
        """Initialize Whisper model"""
        try:
            import whisper
            self.update_status("Loading Whisper model...")
            self.whisper = whisper.load_model(self.whisper_model.get())
            self.update_status("Whisper model loaded")
        except ImportError:
            messagebox.showerror("Whisper Not Found", 
                               "Please install whisper: pip install openai-whisper")
            self.enable_voice_input.set(False)
        except Exception as e:
            messagebox.showerror("Whisper Error", f"Failed to load Whisper: {str(e)}")
            self.enable_voice_input.set(False)
    
    def toggle_voice_recording(self):
        """Toggle voice recording"""
        if not self.whisper:
            self.init_whisper()
            if not self.whisper:
                return
        
        if self.is_recording:
            self.stop_voice_recording()
        else:
            self.start_voice_recording()
    
    def start_voice_recording(self):
        """Start voice recording"""
        self.is_recording = True
        self.mic_btn.configure(text="⏹", fg_color="#FF4444")
        
        # Start recording in thread
        thread = threading.Thread(target=self._record_audio, daemon=True)
        thread.start()
        
        self.update_status("Recording... Click again to stop")
    
    def stop_voice_recording(self):
        """Stop voice recording"""
        self.is_recording = False
        self.mic_btn.configure(text="🎤", fg_color="transparent")
        
        self.update_status("Processing audio...")
    
    def _record_audio(self):
        """Record audio in thread"""
        try:
            import sounddevice as sd
            import numpy as np
            
            # Recording parameters
            duration = 30  # Max duration
            sample_rate = 16000
            channels = 1
            
            # Record
            recording = []
            
            def callback(indata, frames, time, status):
                if self.is_recording:
                    recording.append(indata.copy())
            
            with sd.InputStream(samplerate=sample_rate, channels=channels, callback=callback):
                while self.is_recording:
                    sd.sleep(100)
            
            # Process recording
            if recording:
                audio_data = np.concatenate(recording, axis=0)
                
                # Save to temp file safely
                import soundfile as sf
                fd, temp_file = tempfile.mkstemp(suffix=".wav")
                os.close(fd)
                try:
                    sf.write(temp_file, audio_data, sample_rate)

                    # Transcribe
                    result = self.whisper.transcribe(temp_file, language=self.whisper_language.get())
                    text = result["text"].strip()

                    # Add to input
                    if text:
                        self.after(0, lambda t=text: self.insert_voice_text(t))
                finally:
                    try:
                        os.unlink(temp_file)
                    except OSError:
                        pass
                
        except ImportError:
            self.after(0, lambda: messagebox.showerror("Missing Dependencies",
                                                      "Please install: pip install sounddevice soundfile"))
        except Exception as e:
            self.after(0, lambda err=str(e): messagebox.showerror("Recording Error", err))
        finally:
            self.after(0, lambda: self.update_status("Ready"))
    
    def insert_voice_text(self, text):
        """Insert voice transcribed text"""
        current = self.message_input.get("1.0", "end-1c").strip()
        if not current:
            self.message_input.insert("1.0", text)
        else:
            self.message_input.insert("end", " " + text)
        
        self.update_input_counter()
        self.message_input.focus_set()
    
    def play_tts(self, text):
        """Play text-to-speech"""
        provider = self.tts_provider.get()
        if provider == "None":
            return
        
        self.update_status(f"Playing TTS ({provider})...")
        
        # Run TTS in thread
        thread = threading.Thread(target=self._play_tts_thread, 
                                args=(text, provider), daemon=True)
        thread.start()
    
    def _play_tts_thread(self, text, provider):
        """TTS playback in thread"""
        try:
            if provider == "ElevenLabs" and self.api_keys.get("elevenlabs"):
                self._play_elevenlabs_tts(text)
            elif provider == "OpenAI" and self.api_keys.get("openai"):
                self._play_openai_tts(text)
            elif provider == "macOS":
                self._play_macos_tts(text)
            else:
                self.after(0, lambda: self.update_status("TTS provider not configured"))
        except Exception as error:  # Changed 'e' to 'error'
            self.after(0, lambda err=str(error): self.update_status(f"TTS error: {err}"))
    
    def _play_macos_tts(self, text):
        """Play TTS using macOS"""
        if not NSSpeechSynthesizer:
            # Fallback to using the 'say' command
            import subprocess
            voice = self.macos_voice.get()
            try:
                # Use the macOS 'say' command
                cmd = ['say', '-v', voice, text]
                subprocess.run(cmd, check=True)
                self.after(0, lambda: self.update_status("Ready"))
            except Exception as e:
                err_str = str(e)
                self.after(0, lambda msg=err_str: self.update_status(f"TTS error: {msg}"))
            return
            
        synthesizer = NSSpeechSynthesizer.alloc().init()
        voice = self.macos_voice.get()
        
        # Set voice
        for available_voice in NSSpeechSynthesizer.availableVoices():
            if voice in available_voice:
                synthesizer.setVoice_(available_voice)
                break
        
        synthesizer.startSpeakingString_(text)
        while synthesizer.isSpeaking():
            pass
        
        self.after(0, lambda: self.update_status("Ready"))
    
    def _play_openai_tts(self, text):
        """Play TTS using OpenAI"""
        if not MIXER_AVAILABLE:
            self.update_status("Audio playback unavailable (pygame.mixer missing)")
            return
        client = openai.OpenAI(api_key=self.api_keys["openai"])

        response = client.audio.speech.create(
            model=self.openai_tts_model.get(),
            voice=self.openai_tts_voice.get(),
            input=text
        )

        fd, temp_file = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        try:
            response.stream_to_file(temp_file)

            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        finally:
            try:
                os.unlink(temp_file)
            except OSError:
                pass
        self.after(0, lambda: self.update_status("Ready"))
    
    def _play_elevenlabs_tts(self, text):
        """Play TTS using ElevenLabs"""
        if not MIXER_AVAILABLE:
            self.update_status("Audio playback unavailable (pygame.mixer missing)")
            return
        voice_id = self.elevenlabs_voice.get()
        if not voice_id:
            self.after(0, lambda: self.update_status("No ElevenLabs voice selected"))
            return
        
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
        headers = {
            "xi-api-key": self.api_keys["elevenlabs"],
            "Content-Type": "application/json"
        }
        data = {
            "text": text,
            "model_id": "eleven_monolingual_v1",
            "voice_settings": {
                "stability": 0.5,
                "similarity_boost": 0.5
            }
        }
        
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()

        fd, temp_file = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        try:
            with open(temp_file, 'wb') as f:
                f.write(response.content)

            pygame.mixer.music.load(temp_file)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10)
        finally:
            try:
                os.unlink(temp_file)
            except OSError:
                pass
        self.after(0, lambda: self.update_status("Ready"))
    
    def show_prompt_templates(self):
        """Show prompt templates dialog"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Prompt Templates")
        dialog.geometry("700x500")
        dialog.transient(self)
        dialog.grab_set()
        
        # Templates list
        templates = [
            ("Default Assistant", "You are a helpful AI assistant."),
            ("Code Expert", "You are an expert programmer. Provide clear, well-commented code with explanations. Follow best practices and suggest optimizations."),
            ("Creative Writer", "You are a creative writer with a talent for storytelling. Help with narrative structure, character development, dialogue, and descriptive prose."),
            ("Academic", "You are an academic assistant. Provide detailed, well-researched responses with citations when possible. Use formal language and structured arguments."),
            ("Business Analyst", "You are a business analyst. Provide data-driven insights, strategic recommendations, and professional analysis."),
            ("Teacher", "You are a patient teacher. Explain concepts clearly, provide examples, and check understanding. Adapt explanations to the student's level."),
            ("Concise", "You are a concise assistant. Provide brief, to-the-point responses without unnecessary elaboration."),
        ]
        
        # Scrollable list
        list_frame = ctk.CTkScrollableFrame(dialog)
        list_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Template buttons
        for name, prompt in templates:
            template_frame = ctk.CTkFrame(list_frame, corner_radius=10)
            template_frame.pack(fill="x", pady=5)
            
            btn = ctk.CTkButton(
                template_frame,
                text=name,
                font=ctk.CTkFont(size=FONT_SIZES["normal"], weight="bold"),
                anchor="w",
                fg_color="transparent",
                hover_color=("gray80", "gray30"),
                command=lambda p=prompt: self.apply_template(p, dialog)
            )
            btn.pack(fill="x", padx=10, pady=(10, 5))
            
            preview = ctk.CTkLabel(
                template_frame,
                text=prompt[:100] + "..." if len(prompt) > 100 else prompt,
                font=ctk.CTkFont(size=FONT_SIZES["small"]),
                text_color=("gray60", "gray40"),
                wraplength=600,
                justify="left",
                anchor="w"
            )
            preview.pack(fill="x", padx=20, pady=(0, 10))
        
        # Close button
        ctk.CTkButton(
            dialog,
            text="Close",
            command=dialog.destroy,
            corner_radius=8
        ).pack(pady=20)
    
    def apply_template(self, prompt, dialog):
        """Apply a prompt template"""
        self.system_prompt.delete("1.0", "end")
        self.system_prompt.insert("1.0", prompt)
        dialog.destroy()
        self.update_status("Template applied")
    
    def save_default_prompt(self):
        """Save current prompt as default"""
        prompt = self.system_prompt.get("1.0", "end-1c").strip()
        self.config["default_system_prompt"] = prompt
        save_config(self.config)
        self.update_status("Default prompt saved")
    
    def show_shortcuts_help(self):
        """Show keyboard shortcuts help"""
        shortcuts = [
            ("⌘N", "New conversation"),
            ("⇧⌘N", "New folder"),
            ("⌘W", "Close window"),
            ("⌘E", "Edit last message"),
            ("⌘F", "Search in chat"),
            ("⇧⌘F", "Search all chats"),
            ("⌘R", "Regenerate response"),
            ("Enter", "Send message"),
            ("Shift+Enter", "New line in message"),
            ("Escape", "Stop generation"),
            ("⌘S", "Toggle sidebar"),
            ("⌘/", "Toggle status bar"),
            ("⌘+", "Increase font size"),
            ("⌘-", "Decrease font size"),
            ("⌘0", "Reset font size"),
        ]
        
        dialog = ctk.CTkToplevel(self)
        dialog.title("Keyboard Shortcuts")
        dialog.geometry("400x600")
        dialog.transient(self)
        
        ctk.CTkLabel(
            dialog,
            text="Keyboard Shortcuts",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(pady=20)
        
        shortcuts_frame = ctk.CTkScrollableFrame(dialog)
        shortcuts_frame.pack(fill="both", expand=True, padx=20)
        
        for i, (key, desc) in enumerate(shortcuts):
            row_frame = ctk.CTkFrame(shortcuts_frame, fg_color="transparent")
            row_frame.pack(fill="x", pady=5)
            
            ctk.CTkLabel(
                row_frame,
                text=key,
                font=ctk.CTkFont(size=FONT_SIZES["normal"], weight="bold"),
                width=150,
                anchor="w"
            ).pack(side="left", padx=(20, 10))
            
            ctk.CTkLabel(
                row_frame,
                text=desc,
                font=ctk.CTkFont(size=FONT_SIZES["normal"]),
                anchor="w"
            ).pack(side="left")
        
        ctk.CTkButton(
            dialog,
            text="Close",
            command=dialog.destroy,
            corner_radius=8
        ).pack(pady=20)
    
    def show_conversation_menu(self, event, conv_id):
        """Show context menu for conversation"""
        menu = tkMenu(self, tearoff=0)
        menu.add_command(label="Rename", command=lambda: self.rename_conversation(conv_id))
        menu.add_command(label="Duplicate", command=lambda: self.duplicate_conversation(conv_id))
        menu.add_command(label="Pin/Unpin", command=lambda: self.toggle_pin_conversation(conv_id))
        menu.add_separator()
        menu.add_command(label="Archive", command=lambda: self.archive_conversation(conv_id))
        menu.add_command(label="Delete", command=lambda: self.delete_conversation(conv_id))
        menu.post(event.x_root, event.y_root)
    
    def rename_conversation(self, conv_id):
        """Rename selected conversation"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT title FROM conversations WHERE id = ?", (conv_id,))
        current_title = cursor.fetchone()[0]
        conn.close()
        
        dialog = ctk.CTkToplevel(self)
        dialog.title("Rename Conversation")
        dialog.geometry("400x150")
        dialog.transient(self)
        dialog.grab_set()
        
        ctk.CTkLabel(
            dialog,
            text="New title:"
        ).pack(pady=10)
        
        title_var = tk.StringVar(value=current_title)
        title_entry = ctk.CTkEntry(
            dialog,
            textvariable=title_var,
            corner_radius=10
        )
        title_entry.pack(fill="x", padx=20, pady=10)
        title_entry.focus_set()
        title_entry.select_range(0, "end")
        
        def do_rename():
            new_title = title_var.get().strip()
            if new_title:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("UPDATE conversations SET title = ? WHERE id = ?",
                             (new_title, conv_id))
                conn.commit()
                conn.close()
                
                if conv_id == self.current_conversation_id:
                    self.chat_title.configure(text=new_title)
                
                self.load_conversations()
            dialog.destroy()
        
        title_entry.bind("<Return>", lambda e: do_rename())
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="Rename",
            command=do_rename,
            corner_radius=8
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            corner_radius=8,
            fg_color=("gray70", "gray30")
        ).pack(side="left", padx=5)
    
    def duplicate_conversation(self, conv_id):
        """Duplicate selected conversation"""
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("SELECT title, system_prompt FROM conversations WHERE id = ?",
                      (conv_id,))
        title, system_prompt = cursor.fetchone()
        
        now = datetime.now().isoformat()
        cursor.execute("""
            INSERT INTO conversations (title, created_at, last_active_at, system_prompt)
            VALUES (?, ?, ?, ?)
        """, (f"{title} (Copy)", now, now, system_prompt))
        new_conv_id = cursor.lastrowid
        
        cursor.execute("""
            SELECT role, content, attachments FROM messages 
            WHERE conversation_id = ? 
            ORDER BY timestamp
        """, (conv_id,))
        messages = cursor.fetchall()
        
        for role, content, attachments in messages:
            cursor.execute("""
                INSERT INTO messages (conversation_id, role, content, timestamp, attachments)
                VALUES (?, ?, ?, ?, ?)
            """, (new_conv_id, role, content, now, attachments))
        
        conn.commit()
        conn.close()
        
        self.load_conversations()
        self.update_status(f"Duplicated: {title}")
    
    def toggle_pin_conversation(self, conv_id):
        """Toggle pin status of conversation"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT pinned FROM conversations WHERE id = ?", (conv_id,))
        current_pinned = cursor.fetchone()[0]
        
        cursor.execute("UPDATE conversations SET pinned = ? WHERE id = ?",
                      (1 - current_pinned, conv_id))
        conn.commit()
        conn.close()
        
        self.load_conversations()
        self.update_status("Conversation " + ("pinned" if not current_pinned else "unpinned"))
    
    def archive_conversation(self, conv_id):
        """Archive selected conversation"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE conversations SET archived = 1 WHERE id = ?",
                      (conv_id,))
        conn.commit()
        conn.close()
        
        if conv_id == self.current_conversation_id:
            self.create_new_conversation()
        
        self.load_conversations()
        self.update_status("Conversation archived")
    
    def delete_conversation(self, conv_id):
        """Delete selected conversation"""
        if messagebox.askyesno("Delete Conversation", 
                              "Are you sure you want to delete this conversation?"):
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM messages WHERE conversation_id = ?", (conv_id,))
            cursor.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
            conn.commit()
            conn.close()
            
            if conv_id == self.current_conversation_id:
                self.create_new_conversation()
            
            self.load_conversations()
            self.update_status("Conversation deleted")
    
    def delete_current_conversation(self):
        """Delete the current conversation"""
        if self.current_conversation_id:
            self.delete_conversation(self.current_conversation_id)
    
    def move_conversation_to_folder(self, conv_id, folder_id):
        """Move conversation to a different folder"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE conversations SET folder_id = ? WHERE id = ?", (folder_id, conv_id))
        conn.commit()
        conn.close()
        self.load_conversations()
    
    def delete_all_messages(self):
        """Delete all messages in current conversation"""
        if not self.current_conversation_id:
            return
        
        if messagebox.askyesno("Delete All Messages", 
                              "Delete all messages in this conversation? This cannot be undone."):
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM messages WHERE conversation_id = ?",
                         (self.current_conversation_id,))
            conn.commit()
            conn.close()
            
            # Clear UI
            for widget in self.message_widgets:
                widget.destroy()
            self.message_widgets.clear()
            self.conversation_messages.clear()
            
            self.update_token_display()
            self.update_status("All messages deleted")
    
    def reset_context(self):
        """Reset conversation context"""
        if messagebox.askyesno("Reset Context", 
                              "Clear conversation memory? The AI will forget all previous messages."):
            self.conversation_messages.clear()
            self.update_status("Context reset")
    
    def clear_context_marker(self):
        """Clear context marker (placeholder)"""
        self.update_status("Context marker cleared")
    
    def select_next_conversation(self):
        """Select next conversation in list"""
        if not self.conversations:
            return
        
        current_index = -1
        for i, (conv_id, _) in enumerate(self.conversations):
            if conv_id == self.current_conversation_id:
                current_index = i
                break
        
        next_index = (current_index + 1) % len(self.conversations)
        self.load_conversation(self.conversations[next_index][0])
    
    def select_previous_conversation(self):
        """Select previous conversation in list"""
        if not self.conversations:
            return
        
        current_index = -1
        for i, (conv_id, _) in enumerate(self.conversations):
            if conv_id == self.current_conversation_id:
                current_index = i
                break
        
        prev_index = (current_index - 1) % len(self.conversations)
        self.load_conversation(self.conversations[prev_index][0])
    
    def copy_selection(self):
        """Copy selected text"""
        try:
            widget = self.focus_get()
            if hasattr(widget, 'selection_get'):
                text = widget.selection_get()
                self.clipboard_clear()
                self.clipboard_append(text)
                self.update()
                self.update_status("Copied to clipboard")
        except tk.TclError:
            # No selection or widget destroyed — silently ignore
            pass
    
    def close_window(self):
        """Close the window"""
        self.on_closing()
    
    def get_provider_instance(self, provider_name, api_key=None):
        """Unified provider initialization"""
        base_urls = {
            # "Together.ai": "https://api.together.xyz",  # Commented out
            "z.ai": get_zai_base_url(),
            "Mistral": "https://api.mistral.ai/v1",
            "Perplexity": "https://api.perplexity.ai",
            "xAI": "https://api.x.ai/v1",
            "DeepSeek": "https://api.deepseek.com/v1"
        }

        if provider_name == "vLLM (local)":
            # Local vLLM server (OpenAI-compatible, no auth on 127.0.0.1)
            return OpenAIProvider(api_key or "local", "http://127.0.0.1:8080/v1")
        
        if provider_name == "Local (Ollama)":
            return LocalProvider(base_url=self.local_base_url.get())
        elif provider_name in base_urls:
            return OpenAIProvider(api_key or "", base_urls[provider_name])
        else:
            provider_class = PROVIDER_CLASSES.get(provider_name)
            if provider_class:
                return provider_class(api_key or "")
        return None
    
    def load_models(self):
        """Load available models"""
        self.update_status("Loading models...")
        
        thread = threading.Thread(target=self._load_models_thread, daemon=True)
        thread.start()
    
    def _load_models_thread(self):
        """Load models in thread"""
        provider = self.provider_var.get()
        
        try:
            # Get API key
            api_key_mapping = {
                "OpenAI": "openai",
                "Anthropic": "anthropic",
                "Google Gemini": "google",
                "Groq": "groq",
                "z.ai": "zai",
                "OpenRouter": "openrouter",
                # "Together.ai": "together",  # Commented out
                "Mistral": "mistral",
                "Perplexity": "perplexity",
                "xAI": "xai",
                "DeepSeek": "deepseek",
                # "Meta AI": "meta",  # Commented out
                "Local (Ollama)": None,
                "vLLM (local)": None
            }

            api_key = self.api_keys.get(api_key_mapping.get(provider)) if provider != "Local (Ollama)" else None

            # Get provider instance
            provider_instance = self.get_provider_instance(provider, api_key)
            
            if provider_instance:
                try:
                    models = provider_instance.list_models()
                except Exception as error:
                    # If API fails, return empty list
                    models = []
                    self.after(0, lambda err=str(error): self.update_status(f"Failed to fetch models: {err}"))
            else:
                models = []
                self.after(0, lambda: self.update_status(f"No provider instance for {provider}"))
            
            # Sort alphabetically
            models = sorted(models)
            
            self.available_models[provider] = models
            
            self.after(0, self._update_model_menu, models)
            self.after(0, lambda: self.update_status("Models loaded"))
            
        except Exception as e:
            # If error loading models, use empty list
            models = []
            self.after(0, self._update_model_menu, models)
            self.after(0, lambda: self.update_status(f"Error loading models for {provider}"))
    
    def _update_model_menu(self, models):
        """Update model dropdown"""
        if not models:
            # If no models, show message
            models = ["No models available - check API key"]
        
        self.model_combobox.configure(values=models)
        
        # Set default model
        current_model = self.selected_model.get()
        if current_model not in models:
            # Set first model as default
            self.selected_model.set(models[0] if models else "No models available")
    
    def toggle_left_panel(self):
        """Toggle left panel visibility"""
        if self.left_panel_visible.get():
            # Hide panel
            self.conversations_panel.grid_forget()
            self.left_toggle_btn.configure(text="▷")
            self.left_panel_visible.set(False)
            # Update container and main grid to collapse properly
            self.left_container.grid_columnconfigure(0, weight=0)
            self.grid_columnconfigure(0, weight=0, minsize=60)
        else:
            # Show panel
            self.conversations_panel.grid(row=0, column=0, sticky="nsew")
            self.left_toggle_btn.configure(text="◁")
            self.left_panel_visible.set(True)
            # Restore original grid weights
            self.left_container.grid_columnconfigure(0, weight=1)
            self.grid_columnconfigure(0, weight=1, minsize=240)
        
        # Update message wraplengths after panel toggle
        self.after(100, self.update_all_message_wraplengths)
    
    def toggle_right_panel(self):
        """Toggle right panel visibility"""
        if self.right_panel_visible.get():
            # Hide panel
            self.settings_panel.grid_forget()
            self.right_toggle_btn.configure(text="◁")
            self.right_panel_visible.set(False)
            # Update container and main grid to collapse properly
            self.right_container.grid_columnconfigure(1, weight=0)
            self.grid_columnconfigure(2, weight=0, minsize=60)
        else:
            # Show panel
            self.settings_panel.grid(row=0, column=1, sticky="nsew")  # Column 1 within right_container
            self.right_toggle_btn.configure(text="▷")
            self.right_panel_visible.set(True)
            # Restore original grid weights
            self.right_container.grid_columnconfigure(1, weight=1)
            self.grid_columnconfigure(2, weight=1, minsize=300)
        
        # Update message wraplengths after panel toggle
        self.after(100, self.update_all_message_wraplengths)
    
    def toggle_status_bar(self):
        """Toggle status bar visibility"""
        if self.status_bar_visible.get():
            self.status_bar.grid()
        else:
            self.status_bar.grid_remove()
    
    def toggle_compact_sidebar(self):
        """Toggle compact sidebar mode"""
        # Update config
        self.config["compact_sidebar"] = self.compact_sidebar.get()
        save_config(self.config)
        
        # Reload conversations with new style
        self.load_conversations()
    
    def toggle_folders(self):
        """Toggle folder visibility"""
        self.config["show_folders"] = self.show_folders.get()
        save_config(self.config)
        self.load_conversations()
    
    def toggle_hidden_chats(self):
        """Toggle hidden chats visibility"""
        self.config["show_hidden_chats"] = self.show_hidden_chats.get()
        save_config(self.config)
        self.load_conversations()
    
    def update_sort(self):
        """Update conversation sort order"""
        self.config["sort_by"] = self.sort_by.get()
        self.config["sort_order"] = self.sort_order.get()
        save_config(self.config)
        self.load_conversations()
    
    def show_chat_view(self, view_type):
        """Show specific chat view"""
        # Filter conversations based on view type
        if view_type == "favorites":
            # Show only pinned
            pass
        elif view_type == "archived":
            # Show archived
            pass
        elif view_type == "inline":
            # Show inline chats
            pass
        # Reload with filter
        self.load_conversations()
    
    def increase_font_size(self):
        """Increase font size"""
        current = self.font_size_var.get()
        new_size = min(current + 2, 24)
        self.font_size_var.set(new_size)
        self.update_font_sizes(new_size)
    
    def decrease_font_size(self):
        """Decrease font size"""
        current = self.font_size_var.get()
        new_size = max(current - 2, 10)
        self.font_size_var.set(new_size)
        self.update_font_sizes(new_size)
    
    def reset_font_size(self):
        """Reset font size to default"""
        self.font_size_var.set(16)
        self.update_font_sizes(16)
    
    def toggle_full_screen(self):
        """Toggle full screen mode"""
        self.attributes("-fullscreen", not self.attributes("-fullscreen"))
    
    def toggle_zoom(self):
        """Toggle window zoom"""
        if self.state() == "zoomed":
            self.state("normal")
        else:
            self.state("zoomed")
    
    def show_emoji_picker(self):
        """Show emoji picker (placeholder)"""
        messagebox.showinfo("Emoji Picker", "Emoji picker coming soon!")
    
    def create_folder(self):
        """Create a new folder"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("New Folder")
        dialog.geometry("400x150")
        dialog.transient(self)
        dialog.grab_set()
        
        ctk.CTkLabel(
            dialog,
            text="Folder name:",
            font=ctk.CTkFont(size=FONT_SIZES["normal"])
        ).pack(pady=10)
        
        name_var = tk.StringVar()
        name_entry = ctk.CTkEntry(
            dialog,
            textvariable=name_var,
            corner_radius=10
        )
        name_entry.pack(fill="x", padx=20, pady=10)
        name_entry.focus_set()
        
        def create():
            name = name_var.get().strip()
            if name:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO folders (name, created_at)
                    VALUES (?, ?)
                """, (name, datetime.now().isoformat()))
                conn.commit()
                conn.close()
                
                self.load_conversations()
                dialog.destroy()
        
        name_entry.bind("<Return>", lambda e: create())
        
        btn_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(
            btn_frame,
            text="Create",
            command=create,
            corner_radius=8
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Cancel",
            command=dialog.destroy,
            corner_radius=8,
            fg_color=("gray70", "gray30")
        ).pack(side="left", padx=5)
    
    def _show_about(self):
        """Show about dialog"""
        about_text = """LightCHAT Enhanced

A modern, feature-rich AI chat application with support for multiple providers, 
advanced customization, and a beautiful dark theme interface.

Version: 4.0.0
Created with ❤️ using Python and CustomTkinter

Features:
• Multiple AI providers (OpenAI, Anthropic, Google, Groq, and more)
• Streaming responses
• Voice input with Whisper
• Text-to-speech with multiple providers
• File attachments and image analysis
• Markdown rendering and syntax highlighting
• Cost tracking and token counting
• Conversation management and search
• Modern UI with customizable themes
• Background image support with opacity control

© 2024 LightCHAT"""
        
        messagebox.showinfo("About LightCHAT", about_text)
    
    def _run_async_loop(self):
        """Run async event loop in thread"""
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()
    
    def create_tts_settings(self, parent):
        """Create TTS settings tab"""
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True)
        
        # TTS Provider
        ctk.CTkLabel(scroll_frame, text="TTS Provider:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        
        tts_providers = ["None", "macOS", "OpenAI", "ElevenLabs"]
        tts_menu = ctk.CTkComboBox(
            scroll_frame,
            values=tts_providers,
            variable=self.tts_provider,
            command=self.on_tts_provider_change
        )
        tts_menu.pack(fill="x", pady=10)
        
        # Provider-specific settings
        self.tts_settings_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        self.tts_settings_frame.pack(fill="x", pady=10)
        
        # Auto-play TTS
        self.auto_play_tts_check = ctk.CTkCheckBox(
            scroll_frame,
            text="Auto-play responses",
            variable=self.auto_play_tts
        )
        self.auto_play_tts_check.pack(anchor="w", pady=10)
        
        # Voice settings based on provider
        self.update_tts_settings()
    
    def create_advanced_settings(self, parent):
        """Create advanced settings tab"""
        scroll_frame = ctk.CTkScrollableFrame(parent, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True)
        
        # System prompt
        ctk.CTkLabel(scroll_frame, text="System Prompt:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(10, 0))
        
        self.system_prompt = ctk.CTkTextbox(
            scroll_frame,
            height=150,
            wrap="word",
            font=ctk.CTkFont(size=FONT_SIZES["normal"]),
            corner_radius=10
        )
        self.system_prompt.pack(fill="x", pady=10)
        self.system_prompt.insert("1.0", self.config.get("default_system_prompt", 
                                                        "You are a helpful AI assistant."))
        
        # Template buttons
        template_frame = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        template_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(
            template_frame,
            text="◫ Templates",
            width=100,
            height=30,
            corner_radius=6,
            command=self.show_prompt_templates
        ).pack(side="left", padx=5)
        
        ctk.CTkButton(
            template_frame,
            text="💾 Save Default",
            width=100,
            height=30,
            corner_radius=6,
            command=self.save_default_prompt
        ).pack(side="left", padx=5)
        
        # Context limit
        ctk.CTkLabel(scroll_frame, text="Context Limit:", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(20, 0))
        
        context_values = ["Last 10 Messages", "Last 50 Messages", "Last 100 Messages", "All Messages"]
        self.context_limit = tk.StringVar(value=self.config.get("context_limit", "All Messages"))
        context_menu = ctk.CTkComboBox(
            scroll_frame,
            values=context_values,
            variable=self.context_limit
        )
        context_menu.pack(fill="x", pady=10)
        
        # Whisper settings
        if self.config.get("enable_voice_input", False):
            ctk.CTkLabel(scroll_frame, text="Voice Input (Whisper):", font=ctk.CTkFont(weight="bold")).pack(anchor="w", pady=(20, 0))
            
            # Model selection
            whisper_models = ["tiny", "base", "small", "medium", "large"]
            whisper_model_menu = ctk.CTkComboBox(
                scroll_frame,
                values=whisper_models,
                variable=self.whisper_model
            )
            whisper_model_menu.pack(fill="x", pady=10)
            
            # Language
            whisper_lang_entry = ctk.CTkEntry(
                scroll_frame,
                placeholder_text="Language code (e.g., en, es, fr)",
                textvariable=self.whisper_language
            )
            whisper_lang_entry.pack(fill="x", pady=10)
    
    def set_max_tokens(self, value):
        """Set max tokens from preset buttons"""
        # Convert K notation to actual numbers
        if value.endswith("K"):
            tokens = int(value[:-1]) * 1024
        else:
            tokens = int(value)
        
        self.max_tokens.set(tokens)
    
    def has_code_blocks(self, content):
        """Check if content has code blocks"""
        return "```" in content
    
    def has_markdown(self, content):
        """Check if content has markdown formatting"""
        patterns = [r'\*\*.*?\*\*', r'\*.*?\*', r'`.*?`', r'^#+\s', r'^\s*[-*]\s']
        for pattern in patterns:
            if re.search(pattern, content, re.MULTILINE):
                return True
        return False
    
    def render_markdown_content(self, parent, content, fg_color="transparent"):
        """Render markdown with syntax highlighting for code blocks"""
        # Split content by code blocks
        code_pattern = r'```(\w+)?\n(.*?)```'
        parts = re.split(code_pattern, content, flags=re.DOTALL)
        
        current_row = 0
        for i, part in enumerate(parts):
            if i % 3 == 0:  # Regular text
                if part.strip():
                    # Convert markdown to formatted text
                    formatted_text = part
                    
                    # Bold text
                    formatted_text = re.sub(r'\*\*(.*?)\*\*', r'**\1**', formatted_text)
                    
                    # Create text widget
                    text_widget = ctk.CTkTextbox(
                        parent,
                        wrap="word",
                        height=50,
                        font=ctk.CTkFont(size=FONT_SIZES["normal"]),
                        fg_color=fg_color,
                        activate_scrollbars=False
                    )
                    text_widget.pack(fill="x", pady=(5, 0))
                    text_widget.insert("1.0", formatted_text)
                    text_widget.configure(state="disabled")
                    
                    # Auto-resize based on content
                    lines = formatted_text.count('\n') + 1
                    height = min(max(lines * 25, 50), 300)
                    text_widget.configure(height=height)
                    
            elif i % 3 == 2:  # Code block
                lang = parts[i-1] if i > 0 and parts[i-1] else "text"
                code = part
                self.create_code_block(parent, code, lang)
    
    def create_code_block(self, parent, code, language="text"):
        """Create styled code block with syntax highlighting"""
        # Code block container
        code_frame = ctk.CTkFrame(parent, corner_radius=10, fg_color=("gray20", "gray10"))
        code_frame.pack(fill="x", pady=5)
        
        # Header with language
        header_frame = ctk.CTkFrame(code_frame, fg_color="transparent", height=30)
        header_frame.pack(fill="x", padx=10, pady=(5, 0))
        header_frame.pack_propagate(False)
        
        # Language label
        lang_label = ctk.CTkLabel(
            header_frame,
            text=language.upper() if language else "CODE",
            font=ctk.CTkFont(size=FONT_SIZES["small"], weight="bold"),
            text_color=("gray60", "gray40")
        )
        lang_label.pack(side="left", padx=5)
        
        # Copy button
        copy_btn = ctk.CTkButton(
            header_frame,
            text="Copy",
            width=60,
            height=25,
            corner_radius=6,
            font=ctk.CTkFont(size=FONT_SIZES["small"]),
            command=lambda: self.copy_to_clipboard(code)
        )
        copy_btn.pack(side="right", padx=5)
        
        # Code text with monospace font
        code_text = ctk.CTkTextbox(
            code_frame,
            font=("Courier", FONT_SIZES["normal"]),
            fg_color="transparent",
            height=100,
            wrap="word"
        )
        code_text.pack(fill="both", expand=True, padx=10, pady=(5, 10))
        code_text.insert("1.0", code)
        code_text.configure(state="disabled")
        
        # Auto-resize
        lines = code.count('\n') + 1
        height = min(max(lines * 20 + 20, 100), 400)
        code_text.configure(height=height)
    
    def copy_to_clipboard(self, text):
        """Copy text to clipboard"""
        self.clipboard_clear()
        self.clipboard_append(text)
        self.update()
        self.update_status("Copied to clipboard")
    
    def change_theme(self, theme_name):
        """Change the application theme"""
        # Save theme preference
        self.config["theme"] = theme_name
        save_config(self.config)
        
        # Note: Full theme change would require restarting the app
        messagebox.showinfo("Theme Changed", f"Theme changed to {theme_name}. Please restart the app to apply.")
    
    def update_font_sizes(self, value):
        """Update all font sizes in the application"""
        base_size = int(value)
        FONT_SIZES["small"] = base_size - 2
        FONT_SIZES["normal"] = base_size
        FONT_SIZES["medium"] = base_size + 2
        FONT_SIZES["large"] = base_size + 4
        FONT_SIZES["xlarge"] = base_size + 7
        
        # Save to config
        self.config["font_size"] = base_size
        save_config(self.config)
        
        # Note: Full UI refresh would be needed to apply to existing elements
        messagebox.showinfo("Font Size", "Font size changed. Restart the app for full effect.")
    
    def on_tts_provider_change(self, choice):
        """Handle TTS provider change"""
        self.update_tts_settings()
        
        # Save preference
        self.config["tts_provider"] = choice
        save_config(self.config)
    
    def update_tts_settings(self):
        """Update TTS settings based on selected provider"""
        # Clear existing settings
        for widget in self.tts_settings_frame.winfo_children():
            widget.destroy()
        
        provider = self.tts_provider.get()
        
        if provider == "macOS":
            ctk.CTkLabel(
                self.tts_settings_frame, 
                text="Voice:",
                font=ctk.CTkFont(size=FONT_SIZES["small"], weight="bold")
            ).pack(anchor="w", pady=(5, 0))
            
            voices = get_macos_voices()
            
            # Add search box first
            search_var = tk.StringVar()
            search_entry = ctk.CTkEntry(
                self.tts_settings_frame,
                placeholder_text="Search voices...",
                textvariable=search_var,
                height=28
            )
            search_entry.pack(fill="x", pady=(0, 5))
            
            # Use standard tkinter Listbox for all voices
            listbox_frame = ctk.CTkFrame(self.tts_settings_frame)
            listbox_frame.pack(fill="both", expand=True, pady=5)
            
            # Create scrollbar
            scrollbar = tk.Scrollbar(listbox_frame)
            scrollbar.pack(side="right", fill="y")
            
            # Create listbox with dark theme
            voice_listbox = tk.Listbox(
                listbox_frame,
                yscrollcommand=scrollbar.set,
                height=10,  # Smaller for chat interface
                bg="#2b2b2b",
                fg="white",
                selectbackground="#1f538d",
                selectforeground="white",
                font=("Helvetica", 11),
                borderwidth=0,
                highlightthickness=0
            )
            voice_listbox.pack(side="left", fill="both", expand=True)
            scrollbar.config(command=voice_listbox.yview)
            
            # Function to filter voices
            def update_voice_list(*args):
                voice_listbox.delete(0, tk.END)
                search_term = search_var.get().lower()
                filtered_voices = [v for v in voices if search_term in v.lower()]
                for voice in filtered_voices:
                    voice_listbox.insert(tk.END, voice)
                
                # Restore selection
                current_voice = self.macos_voice.get()
                if current_voice in filtered_voices:
                    index = filtered_voices.index(current_voice)
                    voice_listbox.selection_set(index)
                    voice_listbox.see(index)
            
            search_var.trace("w", update_voice_list)
            
            # Add all voices
            for voice in voices:
                voice_listbox.insert(tk.END, voice)
            
            # Set current selection
            current_voice = self.macos_voice.get()
            if current_voice in voices:
                index = voices.index(current_voice)
                voice_listbox.selection_set(index)
                voice_listbox.see(index)
            
            # Handle selection
            def on_select(event):
                selection = voice_listbox.curselection()
                if selection:
                    selected_voice = voice_listbox.get(selection[0])
                    self.macos_voice.set(selected_voice)
            
            voice_listbox.bind('<<ListboxSelect>>', on_select)
            
            # Add test button
            test_button = ctk.CTkButton(
                self.tts_settings_frame,
                text="Test Voice",
                command=lambda: self.play_tts("You are testing the macOS voice feature in LightCHAT."),
                height=28
            )
            test_button.pack(fill="x", pady=(5, 0))
            
        elif provider == "OpenAI":
            ctk.CTkLabel(self.tts_settings_frame, text="Voice:").pack(anchor="w", pady=(5, 0))
            
            voices = ["alloy", "echo", "fable", "onyx", "nova", "shimmer"]
            voice_menu = ctk.CTkComboBox(
                self.tts_settings_frame,
                values=voices,
                variable=self.openai_tts_voice
            )
            voice_menu.pack(fill="x", pady=5)
            
            ctk.CTkLabel(self.tts_settings_frame, text="Model:").pack(anchor="w", pady=(10, 0))
            
            models = ["tts-1", "tts-1-hd"]
            model_menu = ctk.CTkComboBox(
                self.tts_settings_frame,
                values=models,
                variable=self.openai_tts_model
            )
            model_menu.pack(fill="x", pady=5)
            
        elif provider == "ElevenLabs":
            ctk.CTkLabel(self.tts_settings_frame, text="Voice ID:").pack(anchor="w", pady=(5, 0))
            
            voice_entry = ctk.CTkEntry(
                self.tts_settings_frame,
                placeholder_text="Enter ElevenLabs voice ID",
                textvariable=self.elevenlabs_voice
            )
            voice_entry.pack(fill="x", pady=5)
    
    def create_tooltip(self, widget, text):
        """Create a simple tooltip for a widget"""
        # For now, just a placeholder - could be enhanced with actual tooltip
        pass
    
    def start_rename(self, item_frame, conv_id, current_title):
        """Start inline rename for conversation"""
        # Hide the button
        item_frame.title_btn.pack_forget()
        
        # Create entry for editing
        entry = ctk.CTkEntry(
            item_frame,
            font=ctk.CTkFont(size=FONT_SIZES["normal"]),
            height=40,
            corner_radius=10
        )
        entry.insert(0, current_title.replace("📌 ", ""))
        entry.pack(fill="both", expand=True)
        
        def finish_rename(event=None):
            new_title = entry.get().strip()
            if new_title and new_title != current_title.replace("📌 ", ""):
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("UPDATE conversations SET title = ? WHERE id = ?", (new_title, conv_id))
                conn.commit()
                conn.close()
                
                # Update UI if this is the current conversation
                if conv_id == self.current_conversation_id:
                    self.chat_title.configure(text=new_title)
                
                # Reload conversation list
                self.load_conversations()
            else:
                # Restore button without saving
                entry.destroy()
                item_frame.title_btn.pack(fill="both", expand=True)
        
        def cancel_rename(event=None):
            # Restore button without saving
            entry.destroy()
            item_frame.title_btn.pack(fill="both", expand=True)
        
        entry.bind("<Return>", finish_rename)
        entry.bind("<FocusOut>", finish_rename)
        entry.bind("<Escape>", cancel_rename)
        entry.focus_set()
        entry.select_range(0, tk.END)
    
    def schedule_auto_title(self, conv_id):
        """Schedule automatic title generation after 3 minutes"""
        if conv_id not in self.conversation_start_times:
            self.conversation_start_times[conv_id] = datetime.now()
            # Schedule auto-title after 3 minutes (180000 ms)
            self.after(180000, lambda: self.auto_generate_title(conv_id))
    
    def auto_generate_title(self, conv_id):
        """Generate title from conversation context"""
        if conv_id != self.current_conversation_id:
            return
        
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Check if still titled "New Conversation"
        cursor.execute("SELECT title FROM conversations WHERE id = ?", (conv_id,))
        result = cursor.fetchone()
        if not result:
            conn.close()
            return
            
        current_title = result[0]
        
        if current_title == "New Conversation":
            # Get first few user messages
            cursor.execute("""
                SELECT content FROM messages 
                WHERE conversation_id = ? AND role = 'user' 
                ORDER BY timestamp LIMIT 3
            """, (conv_id,))
            messages = cursor.fetchall()
            
            if messages:
                # Use first message or combine multiple
                context = " ".join([m[0][:100] for m in messages])
                
                # Create a concise title from the context
                # Remove special characters and limit length
                new_title = context.strip()
                new_title = new_title.replace('\n', ' ').replace('\r', '')
                
                # Limit to 40 characters
                if len(new_title) > 40:
                    new_title = new_title[:37] + "..."
                
                cursor.execute("UPDATE conversations SET title = ? WHERE id = ?", 
                             (new_title, conv_id))
                conn.commit()
                
                # Update UI
                self.chat_title.configure(text=new_title)
                self.load_conversations()
        
        conn.close()
    
    def load_background_image(self):
        """Load and display background image"""
        try:
            bg_path = os.path.join(os.path.dirname(__file__), "backgrounds", "gradient_waves.png")
            if os.path.exists(bg_path):
                image = Image.open(bg_path)
                self.original_background = image
                self.update_background_opacity(self.background_opacity.get())
        except Exception as e:
            print(f"Background image not loaded: {e}")
    
    def update_background_opacity(self, value):
        """Update background opacity"""
        opacity = float(value)
        self.opacity_label.configure(text=f"{int(opacity * 100)}%")

        # Debounce config save — don't hit disk on every slider tick
        self.config["background_opacity"] = opacity
        if hasattr(self, '_opacity_save_timer') and self._opacity_save_timer:
            self.after_cancel(self._opacity_save_timer)
        self._opacity_save_timer = self.after(500, lambda: save_config(self.config))
        
        # Apply opacity to background
        # This would require updating the messages frame background
        # For now, just update the alpha value
        if opacity == 0:
            # No background
            if hasattr(self, 'messages_frame'):
                self.messages_frame.configure(fg_color="transparent")
        else:
            # Apply background with opacity
            # This is simplified - actual implementation would blend the image
            if hasattr(self, 'messages_frame'):
                # Calculate color based on opacity
                gray_value = int(255 - (opacity * 50))  # Darker as opacity increases
                color = f"#{gray_value:02x}{gray_value:02x}{gray_value:02x}"
                self.messages_frame.configure(fg_color=color)
    
    def highlight_search_results(self, search_term):
        """Highlight search results in messages"""
        search_lower = search_term.lower()
        found_count = 0
        
        for widget in self.message_widgets:
            if hasattr(widget, 'message_content'):
                content = widget.message_content
                if search_lower in content.lower():
                    found_count += 1
                    
                    # Add highlight background to bubble
                    try:
                        if widget.winfo_exists():
                            for child in widget.winfo_children():
                                if child.winfo_exists() and isinstance(child, ctk.CTkFrame):
                                    for subchild in child.winfo_children():
                                        if subchild.winfo_exists() and isinstance(subchild, ctk.CTkFrame):
                                            subchild.configure(fg_color=("#FFE066", "#665500"))
                    except tk.TclError:
                        # Widget was destroyed, skip
                        pass
                    
                    # Scroll to first match
                    if found_count == 1:
                        self.update_idletasks()
                        self.messages_frame._parent_canvas.yview_moveto(
                            widget.winfo_y() / self.messages_frame.winfo_reqheight()
                        )
        
        self.update_status(f"Found {found_count} matches")
        
        # Clear highlights after 5 seconds
        if hasattr(self, 'clear_highlight_timer'):
            self.after_cancel(self.clear_highlight_timer)
        self.clear_highlight_timer = self.after(5000, self.clear_search_highlights)

    def manage_templates(self):
        """Manage conversation templates with save/load functionality"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("Manage Templates")
        dialog.geometry("700x600")
        dialog.transient(self)
        dialog.grab_set()
        
        # Header
        header_frame = ctk.CTkFrame(dialog, fg_color="transparent")
        header_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(
            header_frame,
            text="Conversation Templates",
            font=ctk.CTkFont(size=FONT_SIZES["large"], weight="bold")
        ).pack(side="left")
        
        # Add new template button
        ctk.CTkButton(
            header_frame,
            text="+ Add Template",
            command=lambda: self.add_new_template(dialog),
            corner_radius=8
        ).pack(side="right")
        
        # Templates list
        list_frame = ctk.CTkScrollableFrame(dialog)
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Load templates from database
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, prompt, description FROM templates ORDER BY name")
        templates = cursor.fetchall()
        conn.close()
        
        # Display templates
        for template_id, name, prompt, description in templates:
            template_frame = ctk.CTkFrame(list_frame, corner_radius=10)
            template_frame.pack(fill="x", pady=5)
            
            info_frame = ctk.CTkFrame(template_frame, fg_color="transparent")
            info_frame.pack(fill="x", padx=10, pady=10)
            
            ctk.CTkLabel(
                info_frame,
                text=name,
                font=ctk.CTkFont(size=FONT_SIZES["normal"], weight="bold"),
                anchor="w"
            ).pack(anchor="w")
            
            if description:
                ctk.CTkLabel(
                    info_frame,
                    text=description,
                    font=ctk.CTkFont(size=FONT_SIZES["small"]),
                    text_color=("gray60", "gray40"),
                    anchor="w"
                ).pack(anchor="w")
            
            # Buttons
            btn_frame = ctk.CTkFrame(template_frame, fg_color="transparent")
            btn_frame.pack(side="right", padx=10)
            
            ctk.CTkButton(
                btn_frame,
                text="Use",
                width=60,
                height=30,
                corner_radius=6,
                command=lambda p=prompt: self.apply_template(p, dialog)
            ).pack(side="left", padx=2)
            
            ctk.CTkButton(
                btn_frame,
                text="Delete",
                width=60,
                height=30,
                corner_radius=6,
                fg_color="#FF4444",
                hover_color="#FF0000",
                command=lambda tid=template_id: self.delete_template(tid, dialog)
            ).pack(side="left", padx=2)

    def add_new_template(self, parent_dialog):
        """Add a new template"""
        dialog = ctk.CTkToplevel(self)
        dialog.title("New Template")
        dialog.geometry("500x400")
        dialog.transient(parent_dialog)
        dialog.grab_set()
        
        # Name
        ctk.CTkLabel(dialog, text="Template Name:").pack(anchor="w", padx=20, pady=(20, 5))
        name_entry = ctk.CTkEntry(dialog, corner_radius=10)
        name_entry.pack(fill="x", padx=20, pady=(0, 10))
        
        # Description
        ctk.CTkLabel(dialog, text="Description (optional):").pack(anchor="w", padx=20, pady=(10, 5))
        desc_entry = ctk.CTkEntry(dialog, corner_radius=10)
        desc_entry.pack(fill="x", padx=20, pady=(0, 10))
        
        # Prompt
        ctk.CTkLabel(dialog, text="System Prompt:").pack(anchor="w", padx=20, pady=(10, 5))
        prompt_text = ctk.CTkTextbox(dialog, height=150, corner_radius=10)
        prompt_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Pre-fill with current system prompt
        current_prompt = self.system_prompt.get("1.0", "end-1c").strip()
        if current_prompt:
            prompt_text.insert("1.0", current_prompt)
        
        # Save button
        def save_template():
            name = name_entry.get().strip()
            desc = desc_entry.get().strip()
            prompt = prompt_text.get("1.0", "end-1c").strip()
            
            if name and prompt:
                conn = get_db_connection()
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO templates (name, prompt, description, created_at)
                    VALUES (?, ?, ?, ?)
                """, (name, prompt, desc, datetime.now().isoformat()))
                conn.commit()
                conn.close()
                
                dialog.destroy()
                parent_dialog.destroy()
                self.manage_templates()  # Refresh
            else:
                messagebox.showwarning("Missing Info", "Please provide a name and prompt")
        
        ctk.CTkButton(
            dialog,
            text="Save Template",
            command=save_template,
            corner_radius=8
        ).pack(pady=10)

    def delete_template(self, template_id, parent_dialog):
        """Delete a template"""
        if messagebox.askyesno("Delete Template", "Are you sure you want to delete this template?"):
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM templates WHERE id = ?", (template_id,))
            conn.commit()
            conn.close()
            
            parent_dialog.destroy()
            self.manage_templates()  # Refresh

    def create_folder_ui(self):
        """Add folder UI to conversations panel"""
        # This would go in create_conversations_panel after the search bar
        
        # Folders section
        self.folders_frame = ctk.CTkFrame(self.conversations_list, fg_color="transparent")
        self.folders_frame.pack(fill="x", pady=(10, 0))
        
        # Load and display folders
        self.load_folders()

    def load_folders(self):
        """Load folders from database"""
        if not self.show_folders.get():
            self.folders_frame.pack_forget()
            return
        
        self.folders_frame.pack(fill="x", pady=(10, 0))
        
        # Clear existing
        for widget in self.folders_frame.winfo_children():
            widget.destroy()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, color FROM folders ORDER BY name")
        folders = cursor.fetchall()
        conn.close()
        
        for folder_id, name, color in folders:
            folder_btn = ctk.CTkButton(
                self.folders_frame,
                text=f"📁 {name}",
                height=35,
                corner_radius=8,
                fg_color=color or ("gray80", "gray30"),
                hover_color=("gray70", "gray40"),
                anchor="w",
                command=lambda fid=folder_id: self.filter_by_folder(fid)
            )
            folder_btn.pack(fill="x", pady=2)
            
            # Right-click menu
            folder_btn.bind("<Button-3>", lambda e, fid=folder_id: self.show_folder_menu(e, fid))

    def filter_by_folder(self, folder_id):
        """Filter conversations by folder"""
        self.current_folder_filter = folder_id
        self.load_conversations()  # Reload with filter

    def show_folder_menu(self, event, folder_id):
        """Show folder context menu"""
        menu = tkMenu(self, tearoff=0)
        menu.add_command(label="Rename", command=lambda: self.rename_folder(folder_id))
        menu.add_command(label="Change Color", command=lambda: self.change_folder_color(folder_id))
        menu.add_command(label="Delete", command=lambda: self.delete_folder(folder_id))
        menu.post(event.x_root, event.y_root)

    def rename_folder(self, folder_id):
        """Rename a folder"""
        dialog = ctk.CTkInputDialog(text="Enter new folder name:", title="Rename Folder")
        new_name = dialog.get_input()
        
        if new_name:
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE folders SET name = ? WHERE id = ?", (new_name, folder_id))
            conn.commit()
            conn.close()
            self.load_folders()

    def change_folder_color(self, folder_id):
        """Change folder color"""
        colors = ["#FF6B6B", "#4ECDC4", "#45B7D1", "#F7DC6F", "#BB8FCE", "#85C1E2"]
        
        dialog = ctk.CTkToplevel(self)
        dialog.title("Choose Color")
        dialog.geometry("300x200")
        dialog.transient(self)
        dialog.grab_set()
        
        # Color buttons
        color_frame = ctk.CTkFrame(dialog)
        color_frame.pack(expand=True, fill="both", padx=20, pady=20)
        
        for i, color in enumerate(colors):
            btn = ctk.CTkButton(
                color_frame,
                text="",
                width=60,
                height=40,
                corner_radius=5,
                fg_color=color,
                command=lambda c=color: self.set_folder_color(folder_id, c, dialog)
            )
            btn.grid(row=i//3, column=i%3, padx=5, pady=5)

    def set_folder_color(self, folder_id, color, dialog):
        """Set folder color"""
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE folders SET color = ? WHERE id = ?", (color, folder_id))
        conn.commit()
        conn.close()
        dialog.destroy()
        self.load_folders()

    def validate_api_key(self, provider, api_key):
        """Validate API key by attempting to list models"""
        if not api_key:
            return False, "API key is empty"
        
        try:
            provider_instance = self.get_provider_instance(provider, api_key)
            if provider_instance:
                # Try to list models as a validation check
                models = provider_instance.list_models()
                if models:
                    return True, f"Valid - Found {len(models)} models"
                else:
                    return False, "No models found - check API key"
            return False, "Provider not found"
        except Exception as e:
            return False, f"Invalid: {str(e)}"
    
    def delete_folder(self, folder_id):
        """Delete a folder"""
        if messagebox.askyesno("Delete Folder", "Are you sure? Conversations will not be deleted."):
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM folders WHERE id = ?", (folder_id,))
            cursor.execute("UPDATE conversations SET folder_id = NULL WHERE folder_id = ?", (folder_id,))
            conn.commit()
            conn.close()
            self.load_folders()
    
    def _on_window_resize(self, event=None):
        """Handle window resize events"""
        # Cancel previous timer
        if self._resize_timer:
            self.after_cancel(self._resize_timer)
        
        # Set new timer to update after resize is done
        self._resize_timer = self.after(150, self.update_all_message_wraplengths)
    
    def update_all_message_wraplengths(self):
        """Update wraplength for all visible messages - no longer needed with dynamic bubbles"""
        pass
    
    def clear_search_highlights(self):
        """Clear search result highlights"""
        for widget in self.message_widgets:
            try:
                if widget.winfo_exists():
                    for child in widget.winfo_children():
                        if child.winfo_exists() and isinstance(child, ctk.CTkFrame):
                            for subchild in child.winfo_children():
                                if subchild.winfo_exists() and isinstance(subchild, ctk.CTkFrame):
                                    # Restore original color
                                    if hasattr(widget, 'message_role'):
                                        if widget.message_role == "user":
                                            subchild.configure(fg_color=("#007AFF", "#0051D5"))
                                        else:
                                            subchild.configure(fg_color=("gray90", "gray25"))
            except tk.TclError:
                # Widget was destroyed, skip
                pass
    
    def on_closing(self):
        """Handle window closing with complete settings save"""
        # Save current draft
        if self.current_conversation_id:
            self.save_draft()
        
        # Save ALL configuration settings
        self.config["provider"] = self.provider_var.get()
        self.config["model"] = self.selected_model.get()
        self.config["zai_endpoint"] = self.zai_endpoint_var.get()
        self.config["auto_play_tts"] = self.auto_play_tts.get()
        self.config["show_token_usage"] = self.show_token_usage.get()
        self.config["enable_markdown"] = self.markdown_enabled.get()
        self.config["enable_syntax_highlight"] = self.syntax_highlight_enabled.get()
        self.config["enable_latex"] = self.latex_enabled.get()
        self.config["tts_provider"] = self.tts_provider.get()
        self.config["macos_voice"] = self.macos_voice.get()
        self.config["elevenlabs_voice_id"] = self.elevenlabs_voice.get()
        self.config["openai_tts_voice"] = self.openai_tts_voice.get()
        self.config["openai_tts_model"] = self.openai_tts_model.get()
        self.config["enable_voice_input"] = self.enable_voice_input.get()
        self.config["whisper_model"] = self.whisper_model.get()
        self.config["whisper_language"] = self.whisper_language.get()
        self.config["stream_responses"] = self.stream_responses.get()
        self.config["background_opacity"] = self.background_opacity.get()
        self.config["show_folders"] = self.show_folders.get()
        self.config["show_hidden_chats"] = self.show_hidden_chats.get()
        self.config["compact_sidebar"] = self.compact_sidebar.get()
        self.config["sort_by"] = self.sort_by.get()
        self.config["sort_order"] = self.sort_order.get()
        self.config["local_base_url"] = self.local_base_url.get()
        
        # Persist advanced generation parameters per schema
        try:
            saved_advanced = self.config.get("advanced_params", {}) if isinstance(self.config.get("advanced_params", {}), dict) else {}
            schema_dump = {}
            for k, var in self.advanced_params.items():
                try:
                    schema_dump[k] = var.get()
                except Exception:
                    pass
            saved_advanced[getattr(self, "_param_schema", "universal")] = schema_dump
            self.config["advanced_params"] = saved_advanced
            self.config["advanced_params_version"] = 2
        except Exception as e:
            print(f"Warning: could not persist advanced params: {e}")
        self.config["font_size"] = self.font_size_var.get()
        self.config["theme"] = self.theme_var.get()
        self.config["show_timestamps"] = self.show_timestamps.get()
        self.config["show_token_counts"] = self.show_token_counts.get()
        self.config["context_limit"] = self.context_limit.get() if hasattr(self, 'context_limit') else "All Messages"
        
        save_config(self.config)
        
        # Stop async loop
        self.loop.call_soon_threadsafe(self.loop.stop)
        
        # Destroy window
        self.destroy()

# --- Helper Functions ---
def get_macos_voices():
    """Get available macOS voices"""
    # Complete list of ALL macOS voices from all languages
    return sorted([
        "Aaron", "Agnes", "Aida", "Albert", "Alex", "Alice", "Alix", "Allison", 
        "Allison (Enhanced)", "Alva", "Amelie", "Amélie", "Amira", "Andrea", 
        "Angelica", "Anna", "Arthur", "Astrid", "Audrey", "Aurelie", "Ava", 
        "Ava (Enhanced)", "Ava (Premium)", "Bad News", "Bahh", "Bells", "Binbin", 
        "Boing", "Bruce", "Bubbles", "Carmit", "Catarina", "Catherine", "Cathy", 
        "Cellos", "Cem", "Chantal", "Claire", "Daan", "Damayanti", "Daniel", 
        "Daria", "Deranged", "Dessi", "Diego", "Eddy", "Eddy (English (UK))", 
        "Eddy (English (US))", "Eddy (French (France))", "Eddy (German)", 
        "Eddy (Italian)", "Eddy (Spanish (Spain))", "Ellen", 
        "Ellen (Siri Female (English (Belgium)))", "Emma", "Ewa", "Federica", 
        "Felipe", "Fernanda", "Filip", "Fiona", "Flo", "Flo (English (UK))", 
        "Flo (English (US))", "Flo (French (France))", "Flo (German)", 
        "Flo (Italian)", "Flo (Spanish (Mexico))", "Flo (Spanish (Spain))", 
        "Fred", "Geeta", "Good News", "Gordon", "Grandma", "Grandma (English (UK))", 
        "Grandma (English (US))", "Grandma (French (France))", "Grandma (German)", 
        "Grandma (Italian)", "Grandma (Spanish (Mexico))", "Grandma (Spanish (Spain))", 
        "Grandpa", "Grandpa (English (UK))", "Grandpa (English (US))", 
        "Grandpa (French (France))", "Grandpa (German)", "Grandpa (Italian)", 
        "Grandpa (Spanish (Mexico))", "Grandpa (Spanish (Spain))", "Griet", 
        "Hanhan", "Haohao", "Haruka", "Haruka (Enhanced)", "Hattori", "Helena", 
        "Henrik", "Huihui", "Hysterical", "Ichiro", "Ida", "Ioana", "Iveta", 
        "Jaan", "Jacques", "Jamie", "Jamie (Siri Female (English (UK)))", 
        "Jamie (Siri Male (English (UK)))", "Javier", "Jester", "Jian", "Joana", 
        "Joelle", "Jorge", "Juan", "Junior", "Kanya", "Karen", "Kate", "Katya", 
        "Klara", "Krzysztof", "Kyoko", "Laila", "Laima", "Lana", "Lanlan", 
        "Laura", "Lee", "Lekha", "Lesya", "Lilian", "Lily", "Linh", "Liyang", 
        "Luca", "Luciana", "Maged", "Magnus", "Majed", "Marek", "Mariam", "Marie", 
        "Mariska", "Marisol", "Markus", "Martha", "Martha (Siri Female (English (Ireland)))", 
        "Martin", "Martin (Siri Male (English (Ireland)))", "Mateo", "Mei-Jia", 
        "Meijia", "Melina", "Mia", "Mikko", "Milena", "Mindy", "Mizuki", "Moira", 
        "Monica", "Mónica", "Montse", "Narae", "Narisa", "Nathan", "Nathan (Enhanced)", 
        "Nelly", "Nicky", "Nicky (Siri Female (English (Australia)))", "Nicolas", 
        "Nikos", "Nils", "Nora", "O-ren", "Oliver", "Onni", "Organ", "Oskar", 
        "Otoya", "Paloma", "Paola", "Patricia", "Paulina", "Petra", "Pierre", 
        "Pipe Organ", "Premium Alex", "Princess", "Ralph", "Reed", "Reed (English (UK))", 
        "Reed (English (US))", "Reed (French (Canada))", "Reed (French (France))", 
        "Reed (German)", "Reed (Italian)", "Reed (Spanish (Mexico))", 
        "Reed (Spanish (Spain))", "Rishi", "Rock", "Rock (Siri Male (English (Australia)))", 
        "Rocko", "Rocko (English (UK))", "Rocko (English (US))", "Rocko (French (France))", 
        "Rocko (German)", "Rocko (Italian)", "Rocko (Spanish (Mexico))", 
        "Rocko (Spanish (Spain))", "Ryu", "Samantha", "Samantha (Enhanced)", 
        "Sangeeta", "Sandy", "Sandy (English (UK))", "Sandy (English (US))", 
        "Sandy (French (France))", "Sandy (German)", "Sandy (Italian)", 
        "Sandy (Spanish (Mexico))", "Sandy (Spanish (Spain))", "Sara", "Satu", 
        "Sayaka", "Serena", "Shanshan", "Sharon", "Shasha", "Shelley", 
        "Shelley (English (UK))", "Shelley (English (US))", "Shelley (French (Canada))", 
        "Shelley (French (France))", "Shelley (German)", "Shelley (Italian)", 
        "Shelley (Spanish (Mexico))", "Shelley (Spanish (Spain))", "Sherry", 
        "Silvia", "Simon", "Sin-ji", "Sinji", "Soledad", "Sophie", "Sora", 
        "Stephanie", "Superstar", "Susan", "Susan (Enhanced)", "Tarik", "Tessa", 
        "Thomas", "Tian-Tian", "Tina", "Tingting", "Ting-Ting", "Tom", 
        "Tom (Enhanced)", "Trinoids", "Tünde", "Valeria", "Veena", "Vicki", 
        "Victoria", "Viktor", "Vitoria", "Whisper", "Xander", 
        "Xander (Siri Male (English (New Zealand)))", "Xiaoxiao", "Xiaoyan", 
        "Xuanxuan", "Yannick", "Yaoyao", "Yelda", "Yu-shu", "Yuna", "Yuri", 
        "Yushu", "Zaoli", "Zarvox", "Zhenzhen", "Zhuwei", "Zoe", "Zoe (Enhanced)", 
        "Zoe (Premium)", "Zosia", "Zuzana"
    ])

def get_elevenlabs_voices(api_key):
    """Get available ElevenLabs voices"""
    if not api_key:
        return []
    try:
        response = requests.get(
            "https://api.elevenlabs.io/v1/voices",
            headers={"xi-api-key": api_key},
            timeout=10,
        )
        response.raise_for_status()
        voices = response.json().get("voices", [])
        return [(v["voice_id"], v["name"]) for v in voices]
    except Exception as e:
        print(f"Warning: Could not fetch ElevenLabs voices: {e}")
        return []

# --- Main Entry Point ---
if __name__ == "__main__":
    app = LightChat()
    app.mainloop()