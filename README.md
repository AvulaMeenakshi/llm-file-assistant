# LLM-Powered Resume File Assistant

An AI-powered document processing application that enables users to interact with resume files through natural language queries. The application integrates Large Language Models (LLMs) with structured filesystem tools to automate document extraction, keyword-based candidate identification, and resume summary generation.

The system leverages **OpenRouter** through its OpenAI-compatible API and combines LLM-driven tool selection with deterministic Python validation to ensure accurate candidate counts and reliable file generation.

## Key Features

- Natural language interaction with resume documents.
- LLM-driven function calling using structured JSON Schema definitions.
- Multi-step tool execution and response generation.
- Text extraction from PDF, DOCX, and TXT files.
- Directory listing with extension-based filtering.
- Case-insensitive keyword search with contextual matches.
- Automated candidate identification based on technical skills.
- Individual resume summary generation.
- Deterministic validation of candidate counts and generated files.
- Filesystem access restrictions and structured error handling.
- Command-line interface and interactive Jupyter Notebook support.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.10+ | Core application development |
| OpenRouter | LLM API integration |
| GPT-4o-mini | Default language model |
| OpenAI Python SDK | API communication and structured tool calling |
| PyMuPDF | PDF text extraction |
| python-docx | DOCX text extraction |
| python-dotenv | Environment configuration |
| Jupyter Notebook | Interactive demonstration |
| JSON Schema | Structured tool definitions |

## System Architecture

The application follows a modular architecture that separates LLM orchestration, filesystem operations, and result validation.

```mermaid
flowchart TD
    A[User Query] --> B[CLI / Jupyter Notebook]
    B --> C[LLM File Assistant]
    C --> D[OpenRouter API]
    D --> E[LLM Tool Selection]
    E --> F[Tool Dispatcher]
    F --> G[Argument and Path Validation]
    G --> H[Filesystem Tools]
    H --> I[Resume Documents]
    H --> J[Generated Output Files]
    H --> K[Structured Tool Results]
    K --> C
    C --> D
    D --> L[Final LLM Response]
    K --> M[Deterministic Python Validation]
    L --> N[User Interface]
    M --> N
```

The LLM is responsible for understanding user intent, selecting appropriate tools, and generating natural language responses. Filesystem operations are executed by Python rather than directly by the model.

Structured tool results are used for deterministic validation, reducing dependency on LLM-generated numerical statistics.

## Project Structure

```text
llm-file-assistant/
├── fs_tools.py
├── llm_file_assistant.py
├── demo.ipynb
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── resumes/
└── outputs/
    └── summaries/
```

| Component | Description |
|---|---|
| `fs_tools.py` | Reusable filesystem operations for reading, listing, writing, and searching files |
| `llm_file_assistant.py` | LLM integration, tool definitions, dispatch mechanism, and CLI |
| `demo.ipynb` | Interactive demonstration of filesystem tools and LLM workflows |
| `requirements.txt` | Python application dependencies |
| `.env.example` | Environment configuration template |
| `.gitignore` | Excludes credentials, virtual environments, caches, and generated outputs |
| `resumes/` | Nine synthetic resume documents |
| `outputs/summaries/` | Resume summaries generated during application execution |

The output directories are created dynamically at runtime.

## Prerequisites

- Python 3.10 or later
- Git
- OpenRouter API key
- Internet connectivity for LLM requests

OpenRouter API keys can be obtained from https://openrouter.ai/keys.

## Installation and Configuration

### 1. Clone the repository

```bash
git clone <repository-url>
cd llm-file-assistant
```

### 2. Create a virtual environment

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows**

```powershell
py -m venv .venv
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using the supplied `.env.example` template.

**macOS / Linux**

```bash
cp .env.example .env
```

**Windows**

```powershell
Copy-Item .env.example .env
```

Configure the following environment variables:

```env
OPENROUTER_API_KEY=your_api_key
OPENROUTER_MODEL=openai/gpt-4o-mini
```

The default model is `openai/gpt-4o-mini`. Alternative OpenRouter models supporting structured tool calling can be configured through the environment variable or CLI.

API credentials are excluded from version control through `.gitignore`.

## Application Usage

### Interactive Mode

```bash
python llm_file_assistant.py
```

Interactive mode accepts natural language queries and executes the corresponding filesystem operations.

### Single Query Mode

```bash
python llm_file_assistant.py -q "List all PDF resumes"
```

### Demonstration Mode

```bash
python llm_file_assistant.py --demo
```

Executes the predefined resume processing queries sequentially.

### Custom Model Configuration

```bash
python llm_file_assistant.py --model openai/gpt-4o-mini
```

### Quiet Mode

```bash
python llm_file_assistant.py --quiet
```

Suppresses detailed tool execution logs.

Each query is processed independently without persistent conversational memory.

## Example Queries

The application supports natural language queries such as:

```text
Read all resumes in the resumes folder
```

```text
Find resumes mentioning Python experience
```

```text
Create a summary file for resume_john_doe.pdf
```

```text
Find every resume that mentions AWS
```

```text
List only the DOCX resumes in the resumes folder
```

```text
Read resumes/does_not_exist.pdf
```

The model dynamically selects the appropriate filesystem tools based on the query.

## Core Filesystem Tools

The `fs_tools.py` module provides four reusable filesystem functions.

### 1. Read File

```python
read_file(filepath: str) -> dict
```

Extracts textual content from supported document formats.

**Supported formats:**

- PDF
- DOCX
- TXT

**Capabilities:**

- Text extraction.
- File metadata retrieval.
- Character count calculation.
- Structured success and error responses.
- Graceful handling of unsupported or missing files.

### 2. List Files

```python
list_files(directory: str, extension: str = None) -> list
```

Retrieves files from a specified directory with optional extension-based filtering.

**Returned metadata:**

- Filename
- File size
- Modification date

The extension filter supports values such as `.pdf`, `pdf`, and `PDF`.

### 3. Write File

```python
write_file(filepath: str, content: str) -> dict
```

Creates and writes textual content to a file.

**Capabilities:**

- Automatic creation of missing parent directories.
- UTF-8 encoding.
- Structured success or failure responses.
- Support for TXT, Markdown, JSON, and CSV output formats.

### 4. Search in File

```python
search_in_file(filepath: str, keyword: str) -> dict
```

Performs case-insensitive keyword searches within supported documents.

**Returned information:**

- Keyword match count.
- Character positions.
- Surrounding text for each occurrence.
- Structured execution status.

### Direct API Usage

```python
from fs_tools import (
    read_file,
    list_files,
    write_file,
    search_in_file
)

print(read_file("resumes/resume_john_doe.pdf"))

print(list_files("resumes", extension=".pdf"))

print(search_in_file(
    "resumes/resume_john_doe.pdf",
    "Python"
))

print(write_file(
    "outputs/example.txt",
    "Example output"
))
```

All filesystem tools return JSON-serializable results.

The `read_file`, `write_file`, and `search_in_file` functions return dictionaries containing execution status and relevant result data. The `list_files` function returns a list of file metadata dictionaries or a structured error entry.

## LLM Integration and Tool Calling

The `llm_file_assistant.py` module implements the orchestration layer responsible for communication between the language model and filesystem tools.

### Execution Workflow

1. The application receives a natural language query.
2. The query and structured tool definitions are transmitted to OpenRouter.
3. The language model determines which tools are required.
4. Tool arguments are parsed and validated.
5. The corresponding Python functions are executed.
6. Structured tool results are returned to the language model using the associated tool-call IDs.
7. The model generates a response or requests additional tools.
8. The final response is returned to the user.

The tool-calling loop is limited to eight rounds per query to prevent uncontrolled execution cycles.

### Tool Execution Logs

Tool calls and execution results are displayed during application execution.

Example:

```text
You: Find resumes mentioning Python experience

[tool call] list_files({"directory":"resumes"})
[tool result] 9 file(s)

[tool call] search_in_file({
    "filepath":"resumes/resume_john_doe.pdf",
    "keyword":"Python"
})

[tool result] 2 match(es) for 'Python'

Assistant: ...
```

These logs provide visibility into model-driven tool selection and filesystem execution.

## Deterministic Result Validation

Language models may occasionally generate inaccurate numerical statistics despite receiving correct tool results.

The application supports structured tool-result tracking through the optional `tool_trace` parameter of `run_assistant()`.

The notebook uses captured tool results to perform deterministic validation of:

- Unique resume paths searched.
- Successful and unsuccessful searches.
- Keyword match counts.
- Matching and non-matching candidates.
- Successful summary file writes.
- Generated file existence and content.

Candidate selection is based on actual keyword search results rather than LLM-generated responses.

Summary generation is restricted by the notebook workflow to verified Python-matching candidates. Incomplete searches prevent summary generation until the search results have been validated.

## Jupyter Notebook Demonstration

The interactive notebook provides an end-to-end demonstration of the application's functionality.

Launch JupyterLab from the project directory:

```bash
python -m jupyterlab
```

Open `demo.ipynb` and select the project virtual environment as the Python kernel.

### Part A — Core Filesystem Tools and Security

A single sample candidate, John Doe, is used to demonstrate individual filesystem functions.

The demonstration covers:

- Directory listing.
- Resume content extraction.
- Keyword searching.
- Dynamic file creation.
- Filesystem access restrictions.
- Missing-file error handling.

These operations execute locally without requiring LLM API calls.

### Part B — LLM Integration

The second section demonstrates live LLM-driven tool calling across the complete resume dataset.

| Demonstration | Description |
|---|---|
| Demo 1 | Read all available resumes across supported file formats |
| Demo 2 | Identify candidates mentioning Python experience |
| Demo 3 | Generate individual summaries for verified Python-matching candidates |
| Demo 4 | Demonstrate graceful handling of nonexistent files |
| Output Verification | Validate generated summary files and their contents |

The notebook uses the same tool dispatcher and OpenRouter integration as the command-line application.

## Sample Dataset

The repository contains nine fictional resume documents distributed across three supported file formats.

| File Format | Number of Files |
|---|---:|
| TXT | 6 |
| PDF | 2 |
| DOCX | 1 |
| **Total** | **9** |

### Expected Python Search Results

| Candidate | Python Match |
|---|---|
| Alex Morgan | No |
| David Wilson | Yes |
| Emily Davis | Yes |
| Jane Smith | Yes |
| John Doe | Yes |
| Michael Chen | Yes |
| Priya Shah | No |
| Oliver Brown | No |
| Sarah Lee | No |

### Expected Processing Statistics

| Metric | Expected Result |
|---|---:|
| Total resumes | 9 |
| Resumes searched | 9 |
| Python-matching candidates | 5 |
| Non-matching candidates | 4 |
| Individual summaries generated | 5 |

These statistics are based on the supplied sample dataset. Results are calculated dynamically and will change when resume documents are added, removed, or modified.

## Generated Outputs

Resume summaries are stored in:

```text
outputs/summaries/
```

The notebook generates one individual summary for each verified Python-matching candidate.

Summary content is derived from the extracted resume information and may include:

- Candidate name.
- Professional experience.
- Technical skills.
- Python-related experience.
- Educational qualifications.
- Professional background.

Output verification confirms successful file creation and nonempty content.

Generated files are excluded from version control and can be reproduced through application execution.

## Security and Error Handling

The application incorporates validation and execution restrictions to improve reliability and protect local files.

| Security Mechanism | Description |
|---|---|
| Path validation | Resolves and validates model-requested filesystem paths |
| Read restrictions | Limits model-requested reads, searches, and listings to permitted directories |
| Write restrictions | Restricts model-requested writes to the `outputs/` directory |
| Original document protection | Prevents model-requested modification of source resumes |
| Tool validation | Rejects unknown tools and malformed arguments |
| Read size limit | Restricts file reads to 10 MiB |
| Write size limit | Restricts model-requested writes to 1 MiB |
| Content truncation | Limits large extracted content to 30,000 characters before transmission |
| Execution limit | Restricts the tool-calling loop to eight rounds |
| Credential protection | Loads API credentials through environment variables |
| Error handling | Returns structured errors for failed filesystem operations |

Direct imports of filesystem functions are intended for trusted local execution and do not constitute a security sandbox.

The CLI handles provider-related errors without terminating the interactive application.

## Demo Video

The project demonstration covers the core filesystem tools, live LLM integration, candidate identification, deterministic result validation, automated summary generation, and output verification.

The screen recording is provided as a standalone video file with the project submission.

## Troubleshooting

| Issue | Resolution |
|---|---|
| Missing API key | Configure `OPENROUTER_API_KEY` in the `.env` file |
| HTTP 401 error | Verify the validity of the API key |
| HTTP 402 error | Verify available OpenRouter credits |
| HTTP 429 error | Retry after the provider rate limit resets |
| Tool-calling error | Select an OpenRouter model supporting structured tool calling |
| Module import error | Activate the virtual environment and install dependencies |
| Incorrect notebook kernel | Select the Python interpreter associated with `.venv` |
| File not found | Verify the requested file path and project directory |
| Unexpected summary files | Remove or archive previous generated summaries before rerunning the workflow |
| Incomplete search results | Review tool execution errors and rerun the search before summary generation |

## Limitations

- PDF extraction supports text-based documents. Scanned or image-only PDFs require OCR, which is outside the current implementation scope.
- LLM functionality requires internet connectivity and a valid OpenRouter API key.
- API execution time depends on model availability, provider latency, and request complexity.
- LLM-generated summaries may contain inaccuracies and should be reviewed before use.
- Deterministic validation improves numerical accuracy but does not eliminate all potential LLM errors.
- The application is designed for local execution and does not include production-grade authentication, authorization, or centralized audit logging.
- LLM API usage may incur charges based on OpenRouter pricing.
- Extracted document content is transmitted to the configured LLM provider during AI-powered operations.

All supplied resume documents contain synthetic data and do not represent real individuals.

## Conclusion

The LLM-Powered Resume File Assistant demonstrates the integration of language models with structured filesystem operations through a modular Python architecture.

By combining intelligent tool selection, multi-step execution, filesystem validation, and deterministic result processing, the application provides a foundation for AI-powered document processing, candidate screening, and automated information extraction.