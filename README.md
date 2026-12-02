# File Assistant (`firstAgent`)

A conversational file-management and resume-analysis assistant built with **Streamlit**, **LangChain**, and **Cohere** (`command-a-03-2025`). It can list, read, search, and write `.txt`, `.pdf`, and `.docx` files using natural language.

## Features

- **Chat UI (`app.py`)**: Streamlit web interface with persistent conversation history.
- **LLM Agent (`llm_file_assistant.py`)**: LangChain agent powered by `ChatCohere` with tool-calling support.
- **File Tools (`tools.py`)**:
  - `list_files(directory, extension=None)` — Lists files in a directory with optional extension filtering (e.g., `.pdf`, `.docx`, `.txt`) and metadata (`name`, `filepath`, `extension`, `size_bytes`, `modified_at`).
  - `read_file(filepath)` — Extracts text and metadata from `.txt`, `.pdf` (via `pypdf`), and `.docx` (via `python-docx`) files.
  - `search_in_file(filepath, keyword, context_chars=80)` — Performs case-insensitive keyword search inside `.txt`, `.pdf`, and `.docx` files and returns matching snippets with surrounding context.
  - `write_file(filepath, content)` — Writes UTF-8 text to a file, creating parent directories automatically if needed.

## Project Structure

```text
firstAgent/
├── app.py                     # Streamlit chat interface
├── llm_file_assistant.py      # Cohere-powered LangChain agent setup
├── tools.py                   # LangChain @tool definitions for file operations
├── pyproject.toml             # Project metadata and dependencies
├── .gitignore                 # Excludes .venv, __pycache__, and .env
├── dummy_folder/              # Sample directory for testing non-recursive listing
└── resume_*.{pdf,docx,txt}    # Sample dummy resumes for testing
```

## Prerequisites

- **Python**: `>= 3.13`
- **Cohere API Key**: Required for `ChatCohere` (`command-a-03-2025`).
- **Package Manager**: [`uv`](https://docs.astral.sh/uv/) (recommended) or `pip`.

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/ajuzxx/firstAgent.git
   cd firstAgent
   ```

2. **Install dependencies**

   Using `uv`:
   ```bash
   uv sync
   ```
   Make sure `streamlit`, `langchain`, `langchain-cohere`, and `python-dotenv` are available in your environment if not already installed:
   ```bash
   uv add streamlit langchain langchain-cohere python-dotenv
   ```

3. **Configure environment variables**

   Create a `.env` file in the project root (excluded from Git via `.gitignore`):
   ```env
   COHERE_API_KEY=your_cohere_api_key_here
   ```
   *(The assistant also accepts `COHERE_API` as an alternative variable name.)*

## Running the App

Start the Streamlit UI from the project root:

```bash
uv run streamlit run app.py
```

Then open the local URL shown in your terminal and ask questions such as:
- *"List all PDF resumes in this folder."*
- *"Summarize Aarav Sharma's resume."*
- *"Search for Python across the resumes."*
- *"Write a summary of the candidates to `summary.txt`."*
