# Chatbot CLI with Logging & Persistence

A lightweight Python CLI chatbot built on the OpenAI SDK that supports both local **Ollama** models (`phi4-mini:latest`) and **OpenAI** (`gpt-4o`), complete with structured JSON logging and JSON conversation save/load.

## Features

- **Dual backend support**: Switch between local Ollama (`http://localhost:11434/v1`) and OpenAI via `is_ollama`.
- **Session tracking**: Assigns a UUID `session_id` per `Chatbot` instance.
- **Structured JSON logging**: Logs user inputs, assistant responses, latency, token usage (when available), and errors to both console and `chatbot.log`.
- **Conversation persistence**: Save and reload chat history as JSON (`conversation.json` by default).

## Requirements

- Python 3.9+
- Packages:
  - `openai`
  - `python-dotenv`
- For local mode: [Ollama](https://ollama.com/) running locally with `phi4-mini:latest` pulled (`ollama pull phi4-mini:latest`).
- For OpenAI mode: An `OPENAI_API_KEY` set in your environment or `.env` file.

## Installation

```bash
pip install openai python-dotenv
```

Create a `.env` file in the project directory if using OpenAI:

```env
OPENAI_API_KEY=your_api_key_here
```

## Usage

Run the interactive CLI:

```bash
python chatbot.py
```

Type `exit` or press `Ctrl+C` to quit.

### Switching Models

In `main()`:

```python
is_ollama = True  # Set to False to use OpenAI ("gpt-4o")
```

### Saving & Loading Conversations

```python
bot.save_conversation("conversation.json")
bot.load_conversation("conversation.json")
```

## Logging

Logs are written as JSON strings inside standard log lines to stdout and `chatbot.log`. Handler creation is guarded by `if not logger.handlers:` so instantiating `Chatbot` multiple times does not duplicate log entries.

## Notes & Caveats

- Keep `self.messages` consistent everywhere inside `Chatbot` (avoid mixing `self.message` and `self.messages`).
- Re-raise exceptions inside `chat()`'s `except Exception` block so API/connection errors aren't masked by `UnboundLocalError`.
- Pass `encoding="utf-8"` when reading/writing conversation JSON files.
