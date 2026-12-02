from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from docx import Document
from langchain.tools import tool
from pypdf import PdfReader


def _extract_pdf_text(path: Path) -> str:
    """Extract text from every page of a PDF file."""
    reader = PdfReader(str(path))
    pages_text: list[str] = []
    for index, page in enumerate(reader.pages, start=1):
        extracted = page.extract_text() or ""
        pages_text.append(f"[Page {index}]\n{extracted.strip()}")
    return "\n\n".join(pages_text).strip()


def _extract_docx_text(path: Path) -> str:
    """Extract text from paragraphs and table cells in a DOCX file."""
    doc = Document(str(path))
    parts: list[str] = []

    for paragraph in doc.paragraphs:
        text = paragraph.text.strip()
        if text:
            parts.append(text)

    for table in doc.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                parts.append(" | ".join(row_cells))

    return "\n".join(parts).strip()


def read_file(filepath: str) -> dict[str, Any]:
    """Read a TXT, PDF, or DOCX file and return structured content and metadata."""
    try:
        path = Path(filepath)
        if not path.exists():
            return {"status": "error", "error": f"File not found: {filepath}"}
        if not path.is_file():
            return {"status": "error", "error": f"Path is not a regular file: {filepath}"}

        ext = path.suffix.lower()
        if ext == ".txt":
            content = path.read_text(encoding="utf-8")
        elif ext == ".pdf":
            content = _extract_pdf_text(path)
        elif ext == ".docx":
            content = _extract_docx_text(path)
        else:
            return {
                "status": "error",
                "error": f"Unsupported file format '{ext}'. Supported formats: .txt, .pdf, .docx",
            }

        stat = path.stat()
        return {
            "status": "success",
            "content": content,
            "metadata": {
                "filename": path.name,
                "filepath": str(path.resolve()),
                "extension": ext,
                "size_bytes": stat.st_size,
                "character_count": len(content),
            },
        }
    except Exception as exc:
        return {"status": "error", "error": f"Failed to read '{filepath}': {exc}"}


def list_files(directory: str, extension: str | None = None) -> dict[str, Any] | list[dict[str, Any]]:
    """List files in a directory with optional extension filtering and metadata."""
    try:
        dir_path = Path(directory)
        if not dir_path.exists():
            return {"status": "error", "error": f"Directory not found: {directory}"}
        if not dir_path.is_dir():
            return {"status": "error", "error": f"Path is not a directory: {directory}"}

        normalized_ext: str | None = None
        if extension:
            normalized_ext = extension.lower() if extension.startswith(".") else f".{extension.lower()}"

        files_info: list[dict[str, Any]] = []
        for entry in sorted(dir_path.iterdir(), key=lambda p: p.name.lower()):
            if not entry.is_file():
                continue
            entry_ext = entry.suffix.lower()
            if normalized_ext and entry_ext != normalized_ext:
                continue

            stat = entry.stat()
            modified_iso = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).isoformat()
            files_info.append(
                {
                    "name": entry.name,
                    "filepath": str(entry.resolve()),
                    "extension": entry_ext,
                    "size_bytes": stat.st_size,
                    "modified_at": modified_iso,
                }
            )

        return files_info
    except Exception as exc:
        return {"status": "error", "error": f"Failed to list directory '{directory}': {exc}"}


def write_file(filepath: str, content: str) -> dict[str, Any]:
    """Write text content to a file, creating parent directories if needed."""
    try:
        path = Path(filepath)
        if path.exists() and path.is_dir():
            return {"status": "error", "error": f"Cannot write to '{filepath}': path is an existing directory"}

        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

        return {
            "status": "success",
            "filepath": str(path.resolve()),
            "bytes_written": path.stat().st_size,
            "message": f"Successfully wrote file to {path}",
        }
    except Exception as exc:
        return {"status": "error", "error": f"Failed to write file '{filepath}': {exc}"}


def search_in_file(filepath: str, keyword: str, context_chars: int = 80) -> dict[str, Any]:
    """Search case-insensitively for a keyword inside a TXT, PDF, or DOCX file."""
    if not keyword:
        return {"status": "error", "error": "Keyword must be a non-empty string."}

    window = max(0, context_chars)
    doc_result = read_file(filepath)
    if doc_result.get("status") != "success":
        return doc_result

    content: str = doc_result["content"]
    lower_content = content.lower()
    lower_keyword = keyword.lower()

    matches: list[dict[str, Any]] = []
    search_start = 0

    while True:
        idx = lower_content.find(lower_keyword, search_start)
        if idx == -1:
            break

        snippet_start = max(0, idx - window)
        snippet_end = min(len(content), idx + len(keyword) + window)
        snippet = content[snippet_start:snippet_end]

        prefix = "..." if snippet_start > 0 else ""
        suffix = "..." if snippet_end < len(content) else ""

        matches.append(
            {
                "match_index": idx,
                "matched_text": content[idx : idx + len(keyword)],
                "context": f"{prefix}{snippet}{suffix}",
            }
        )
        search_start = idx + len(keyword)

    return {
        "status": "success",
        "filepath": doc_result["metadata"]["filepath"],
        "keyword": keyword,
        "match_count": len(matches),
        "matches": matches,
    }


@tool
def read_file_tool(filepath: str) -> dict[str, Any]:
    """Read a TXT, PDF, or DOCX file and return its text content and metadata."""
    return read_file(filepath)


@tool
def list_files_tool(directory: str, extension: str | None = None) -> dict[str, Any] | list[dict[str, Any]]:
    """List files in a directory with metadata, optionally filtered by extension like '.pdf' or '.txt'."""
    return list_files(directory, extension)


@tool
def write_file_tool(filepath: str, content: str) -> dict[str, Any]:
    """Write text content to a file path, creating parent folders automatically if needed."""
    return write_file(filepath, content)


@tool
def search_in_file_tool(filepath: str, keyword: str, context_chars: int = 80) -> dict[str, Any]:
    """Search case-insensitively for a keyword in a TXT, PDF, or DOCX file and return matching snippets."""
    return search_in_file(filepath, keyword, context_chars)


TOOLS = [
    read_file_tool,
    list_files_tool,
    write_file_tool,
    search_in_file_tool,
]