"""Filesystem tools for reading, listing, writing, and searching resume files.

Supported input formats: PDF, DOCX, and TXT.
All public functions return JSON-serializable dictionaries/lists and handle
expected filesystem and parsing errors without crashing the caller.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt"}
# write_file only creates plain-text formats so it can never corrupt a PDF/DOCX resume.
WRITABLE_EXTENSIONS = {".txt", ".md", ".json", ".csv"}


def _extract_text(path: Path) -> str:
    """Extract text from a supported file. Raises ValueError for bad formats."""
    suffix = path.suffix.lower()
    if suffix == ".txt":
        # utf-8-sig also handles text files saved with a UTF-8 BOM.
        return path.read_text(encoding="utf-8-sig")
    if suffix == ".pdf":
        try:
            import pymupdf  # PyMuPDF >= 1.24.3
        except ImportError:  # older installs expose the module as "fitz"
            import fitz as pymupdf
        chunks = []
        with pymupdf.open(path) as document:
            for page in document:
                chunks.append(page.get_text("text"))
        return "\n".join(chunks)
    if suffix == ".docx":
        from docx import Document
        document = Document(path)
        chunks = [paragraph.text for paragraph in document.paragraphs]
        # Include table content, which is common in formatted resumes.
        for table in document.tables:
            for row in table.rows:
                chunks.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(part for part in chunks if part)
    raise ValueError(f"Unsupported file type: {suffix or '(no extension)'}")


def read_file(filepath: str) -> dict[str, Any]:
    """Read a PDF, TXT, or DOCX file and return extracted text and metadata."""
    path = Path(filepath).expanduser()
    try:
        if not path.exists():
            return {"success": False, "error": "File not found", "filepath": str(path)}
        if not path.is_file():
            return {"success": False, "error": "Path is not a file", "filepath": str(path)}
        if path.stat().st_size > 10 * 1024 * 1024:
            return {"success": False, "error": "File exceeds 10 MiB", "filepath": str(path)}
        content = _extract_text(path)
        stat = path.stat()
        return {
            "success": True,
            "filepath": str(path.resolve()),
            "filename": path.name,
            "extension": path.suffix.lower(),
            "content": content,
            "metadata": {
                "size_bytes": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat(),
                "character_count": len(content),
            },
        }
    except (OSError, ValueError, ImportError) as exc:
        return {"success": False, "filepath": str(path), "error": str(exc)}
    except Exception as exc:  # Defensive handling for malformed documents.
        return {"success": False, "filepath": str(path), "error": f"Could not parse file: {exc}"}


def list_files(directory: str, extension: str | None = None) -> list[dict[str, Any]]:
    """List files directly inside a directory, optionally filtering by extension."""
    path = Path(directory).expanduser()
    if not path.exists() or not path.is_dir():
        return [{"success": False, "error": "Directory not found or is not a directory",
                 "directory": str(path)}]
    ext = extension.lower() if extension else None
    if ext and not ext.startswith("."):
        ext = "." + ext
    results = []
    try:
        for item in sorted(path.iterdir(), key=lambda p: p.name.lower()):
            if item.is_symlink():
                continue
            if not item.is_file() or (ext and item.suffix.lower() != ext):
                continue
            stat = item.stat()
            results.append({
                "name": item.name,
                "filepath": str(item.resolve()),
                "extension": item.suffix.lower(),
                "size_bytes": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).astimezone().isoformat(),
            })
        return results
    except OSError as exc:
        return [{"success": False, "error": str(exc), "directory": str(path)}]


def write_file(filepath: str, content: str) -> dict[str, Any]:
    """Write UTF-8 text (.txt/.md/.json/.csv) to a file, creating parent directories as required."""
    path = Path(filepath).expanduser()
    if not isinstance(content, str):
        return {"success": False, "filepath": str(path), "error": "Content must be a string"}
    if path.suffix.lower() not in WRITABLE_EXTENSIONS:
        return {"success": False, "filepath": str(path),
                "error": f"Cannot write '{path.suffix or '(no extension)'}' files. "
                         f"Writable types: {', '.join(sorted(WRITABLE_EXTENSIONS))}"}
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return {
            "success": True,
            "filepath": str(path.resolve()),
            "bytes_written": path.stat().st_size,
            "message": "File written successfully",
        }
    except OSError as exc:
        return {"success": False, "filepath": str(path), "error": str(exc)}


def search_in_file(filepath: str, keyword: str) -> dict[str, Any]:
    """Case-insensitively find keyword occurrences and return surrounding context."""
    if not keyword:
        return {"success": False, "error": "Keyword cannot be empty", "filepath": filepath}
    result = read_file(filepath)
    if not result.get("success"):
        return result
    content = result["content"]
    lower_content, lower_keyword = content.lower(), keyword.lower()
    matches = []
    start = 0
    while True:
        index = lower_content.find(lower_keyword, start)
        if index < 0:
            break
        left, right = max(0, index - 80), min(len(content), index + len(keyword) + 80)
        matches.append({
            "match": content[index:index + len(keyword)],
            "position": index,
            "context": content[left:right].replace("\n", " ").strip(),
        })
        start = index + max(1, len(keyword))
    return {
        "success": True,
        "filepath": result["filepath"],
        "filename": result["filename"],
        "keyword": keyword,
        "match_count": len(matches),
        "matches": matches,
    }
