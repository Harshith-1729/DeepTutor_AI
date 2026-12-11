"""Ollama client and chat loop implementation."""

from dataclasses import dataclass
from typing import Callable, List, Optional
from datetime import datetime
import json

import ollama

from tutor.config import MODEL, OLLAMA_HOST, OLLAMA_TOKEN, MAX_TOKENS
from tutor.search import search_web, fetch_page
from tutor.sandbox import run_python


class TutorError(Exception):
    """Custom exception for tutor errors."""
    pass


@dataclass
class TurnCallbacks:
    """Callbacks for streaming turn events."""
    on_text: Callable[[str], None]
    on_thinking: Callable[[str], None]
    on_tool_start: Callable[[str, str], None]
    on_tool_end: Callable[[bool, str], None]


@dataclass
class TurnResult:
    """Result of a turn."""
    text: str
    thinking: Optional[str] = None


def get_client() -> ollama.Client:
    """Get an Ollama client."""
    headers = {"Authorization": f"Bearer {OLLAMA_TOKEN}"} if OLLAMA_TOKEN else None
    return ollama.Client(host=OLLAMA_HOST, headers=headers)


def installed_models(client: ollama.Client) -> List[str]:
    """Get list of installed models."""
    try:
        response = client.list()
        return [m.model for m in response.models]
    except Exception:
        return []


def user_message(prompt: str, image_bytes: Optional[bytes] = None) -> dict:
    """Create a user message for the conversation.
    
    Args:
        prompt: The user's text message
        image_bytes: Optional image data in bytes
        
    Returns:
        A message dict for the conversation
    """
    message: dict = {
        "role": "user",
        "content": prompt,
    }
    
    if image_bytes:
        import base64
        message["images"] = [base64.b64encode(image_bytes).decode()]
    
    return message


def run_turn(
    client: ollama.Client,
    system: str,
    messages: List[dict],
    use_search: bool = True,
    show_thinking: bool = False,
    callbacks: Optional[TurnCallbacks] = None,
) -> TurnResult:
    """Run one turn of the tutoring loop.
    
    Args:
        client: Ollama client
        system: System prompt
        messages: Conversation history
        use_search: Whether to allow web search
        show_thinking: Whether to show model thinking
        callbacks: Callbacks for streaming events
        
    Returns:
        TurnResult with the assistant's response
    """
    
    if callbacks is None:
        callbacks = TurnCallbacks(
            on_text=lambda x: None,
            on_thinking=lambda x: None,
            on_tool_start=lambda x, y: None,
            on_tool_end=lambda x, y: None,
        )
    
    # Define tools available to the model
    tools = [
        {
            "type": "function",
            "function": {
                "name": "run_python",
                "description": "Execute Python code for mathematical calculations",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "code": {
                            "type": "string",
                            "description": "Python code to execute",
                        }
                    },
                    "required": ["code"],
                },
            },
        },
    ]
    
    if use_search:
        tools.extend([
            {
                "type": "function",
                "function": {
                    "name": "search_web",
                    "description": "Search the web for information",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "query": {
                                "type": "string",
                                "description": "Search query",
                            }
                        },
                        "required": ["query"],
                    },
                },
            },
            {
                "type": "function",
                "function": {
                    "name": "fetch_page",
                    "description": "Fetch content from a webpage",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "url": {
                                "type": "string",
                                "description": "URL to fetch",
                            }
                        },
                        "required": ["url"],
                    },
                },
            },
        ])
    
    # Build the chat message with tools. Older/newer ollama clients differ on
    # whether `system=` is accepted, so we always inject the system prompt as the
    # first message.
    chat_messages = [{"role": "system", "content": system}] + messages.copy()

    # Get response from model
    try:
        response = client.chat(
            model=MODEL,
            messages=chat_messages,
            tools=tools if True else None,  # Try with tools first
            stream=True,
            options={
                "num_ctx": MAX_TOKENS,
            },
        )
    except ollama.ResponseError:
        # Retry without tools if not supported
        response = client.chat(
            model=MODEL,
            messages=chat_messages,
            stream=True,
            options={
                "num_ctx": MAX_TOKENS,
            },
        )
    
    # Collect response
    full_response = ""
    for chunk in response:
        if "message" in chunk:
            msg = chunk["message"]
            if "content" in msg:
                content = msg["content"]
                if content:
                    full_response += content
                    callbacks.on_text(content)
    
    return TurnResult(text=full_response)

