import os
from typing import Any

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_cohere import ChatCohere

from tools import TOOLS

# Load variables from .env into the environment
load_dotenv()

SYSTEM_PROMPT = """
You are a helpful file assistant.
The default folder where files and resumes are stored is the parent folder (".").
Whenever a user does not specify a folder or file path, start by listing files in "." using the file tools.
Use the provided tools to list, read, write, and search files whenever needed.
Never invent file contents or claim a file was read or written if a tool fails.
If a tool returns an error status or error message, report the error reason clearly and adapt your next step if appropriate.
""".strip()

_agent: Any = None


def _get_agent() -> Any:
    """Create and cache the Cohere-powered LangChain agent on first use."""
    global _agent
    if _agent is None:
        # Support both COHERE_API_KEY and the COHERE_API key name in .env
        api_key = os.getenv("COHERE_API_KEY") or os.getenv("COHERE_API")
        if not api_key:
            raise ValueError("Missing Cohere API key. Set COHERE_API_KEY (or COHERE_API) in your environment.")

        llm = ChatCohere(
            model="command-a-03-2025",
            cohere_api_key=api_key,
            temperature=0,
        )
        _agent = create_agent(
            model=llm,
            tools=TOOLS,
            system_prompt=SYSTEM_PROMPT,
        )
    return _agent


def ask_assistant(query: str) -> str:
    """Send a query to the file assistant agent and return the final text response."""
    cleaned_query = query.strip()
    if not cleaned_query:
        return "Please enter a question or instruction for the file assistant."

    agent = _get_agent()
    result = agent.invoke({"messages": [{"role": "user", "content": cleaned_query}]})
    last_message = result["messages"][-1]
    return str(last_message.content)