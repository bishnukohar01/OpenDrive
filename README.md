# File Storage API

A lightweight file-management API built with **FastAPI**. It provides HTTP endpoints for uploading, downloading, listing, inspecting, counting, creating, and deleting files and folders stored on the server.

The application separates its HTTP layer (`main.py`) from filesystem operations (`engine.py`). It also serves a home page using Jinja2 templates and exposes static frontend assets.

> **Implementation note:** This README documents the behavior present in the supplied `main.py` and `engine.py`. It does not assume that unimplemented features, authentication, or additional validation exist.

---

## Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [How It Works](#how-it-works)
- [Requirements](#requirements)
- [Installation](#installation)
- [Running the API](#running-the-api)
- [Interactive API Documentation](#interactive-api-documentation)
- [Configuration and Storage](#configuration-and-storage)
- [API Reference](#api-reference)
  - [GET `/`](#get-)
  - [GET `/count`](#get-count)
  - [GET `/names`](#get-names)
  - [GET `/read`](#get-read)
  - [POST `/upload`](#post-upload)
  - [GET `/create_folder`](#get-create_folder)
  - [GET `/file_info`](#get-file_info)
  - [GET `/delete_file`](#get-delete_file)
  - [GET `/delete_folder`](#get-delete_folder)
- [Folder Name Validation](#folder-name-validation)
- [Response and Error Reference](#response-and-error-reference)
- [Example Workflows](#example-workflows)
- [Engine Module Reference](#engine-module-reference)
- [Important Implementation Details](#important-implementation-details)
- [Security Considerations](#security-considerations)
- [Known Limitations and Recommended Fixes](#known-limitations-and-recommended-fixes)
- [Troubleshooting](#troubleshooting)
- [License](#license)

---

## Features

The current implementation provides:

- A home page rendered from a Jinja2 HTML template.
- Static frontend file serving under `/static`.
- File uploads through multipart form data.
- Duplicate filename detection during upload.
- File downloads from the storage directory.
- Recursive file counting.
- Recursive file-name listing.
- Recursive file metadata retrieval.
- Folder creation, including parent folders.
- File deletion.
- Recursive folder deletion.
- Validation of folder names against several invalid characters and reserved Windows device names.

### What is not currently implemented

The supplied Python files do not implement:

- User registration or authentication.
- Authorization or per-user storage.
- API keys or access tokens.
- Upload size limits.
- File type or MIME-type restrictions.
- Pagination for file listings.
- Search or filtering endpoints.
- File overwriting or renaming.
- Folder moving or copying.
- A database or persistent metadata index.
- Rate limiting.
- A documented automated test suite.

Do not assume these capabilities are available.

---

## Project Structure

The application expects the following layout:

```text
project/
│
├── main.py
├── engine/
│   └── engine.py
│
├── storage/
│   └── ...                  # Uploaded and managed files
│
└── frontend/
    ├── static/
    │   └──js/               # CSS, JavaScript, images, etc.
    │   └──css/
    |
    └── template/
        └── index.html       # Home page template
```

### File responsibilities

| File or directory | Responsibility |
|---|---|
| `main.py` | Defines the FastAPI application and HTTP endpoints. |
| `engine.py` | Implements filesystem operations and folder-name validation. |
| `storage/` | Stores uploaded files and folders managed by the application. |
| `frontend/static/` | Contains static frontend assets. |
| `frontend/template/` | Contains Jinja2 HTML templates. |
| `index.html` | Template rendered by the home-page endpoint. |

The `frontend` directories and `index.html` are expected at runtime, but their contents were not included in the supplied Python source.

---

## How It Works

The application has two main layers.

### 1. HTTP layer — `main.py`

`main.py` creates the FastAPI application and defines the endpoints. It receives HTTP requests, extracts query parameters or uploaded files, calls the appropriate engine function, and returns an HTTP response.

The application also:

- Mounts the static directory at `/static`.
- Configures Jinja2 templates.
- Creates a storage directory relative to the location of `main.py`.
- Uses `FileResponse`, `JSONResponse`, `PlainTextResponse`, `HTMLResponse`, and `RedirectResponse` for responses.

### 2. Filesystem layer — `engine.py`

`engine.py` contains the operations that work with files and directories:

- `count_files()`
- `get_file_names_recursive()`
- `get_file_info()`
- `is_valid_folder_name()`
- `create_folder()`
- `delete_file()`
- `delete_folder()`

This separation keeps most filesystem logic outside the HTTP route definitions.

### Request flow

```text
Client
  |
  | HTTP request
  v
FastAPI application (main.py)
  |
  | Validate/extract request parameters
  v
Engine module (engine.py)
  |
  | Filesystem operation
  v
Storage directory
  |
  | Result/status
  v
FastAPI response
  |
  v
Client
```

---

## Requirements

The supplied code imports or relies on the following packages:

| Dependency | Purpose |
|---|---|
| Python | Runs the application. |
| FastAPI | Defines the HTTP API. |
| Uvicorn | Runs the ASGI application. |
| Jinja2 | Renders HTML templates. |
| python-multipart | Parses multipart file-upload requests. |

The following modules are part of Python's standard library and do not need separate installation:

- `pathlib`
- `datetime`
- `re`
- `shutil`

A modern Python installation is recommended. Python 3.10 or newer is a sensible baseline.

---

## Installation

### 1. Clone or download the project

Place `main.py` and `engine.py` in the same project directory.

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
```

Activate it:

**Windows (PowerShell):**

```powershell
.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**

```cmd
.venv\Scripts\activate.bat
```

**Linux/macOS:**

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install fastapi uvicorn jinja2 python-multipart
```

### 4. Create the frontend directories

```text
frontend/
├── static/
└── template/
    └── index.html
```

Provide a valid `index.html` template. The Python code references this file when serving `/`.

The application creates its `storage` directory automatically when `main.py` is imported, provided the parent directory is writable.

---

## Running the API

Run the following command from the project directory:

```bash
uvicorn main:app --reload
```

Explanation:

- `uvicorn` starts the ASGI server.
- `main` identifies the Python module `main.py`.
- `app` identifies the FastAPI instance created in that module.
- `--reload` restarts the server when source files change. It is intended for development, not production.

By default, Uvicorn listens on:

```text
http://127.0.0.1:8000
```

To make the server accessible on other network interfaces:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Only expose the application to an untrusted network after addressing the security concerns described below.

---

## Interactive API Documentation

FastAPI automatically provides interactive documentation for the registered routes.

| Documentation | URL |
|---|---|
| Swagger UI | `http://127.0.0.1:8000/docs` |
| ReDoc | `http://127.0.0.1:8000/redoc` |
| OpenAPI schema | `http://127.0.0.1:8000/openapi.json` |

You can use Swagger UI to inspect endpoints, enter query parameters, and send requests.

---

## Configuration and Storage

### Storage directory

`main.py` defines the storage directory using the location of the source file:

```python
BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = BASE_DIR / "storage"
STORAGE_DIR.mkdir(exist_ok=True)
```

This creates the `storage` directory next to `main.py` if it does not already exist.

The engine separately defines:

```python
STORAGE_DIR = Path("./storage")
```

This engine path is relative to the process's current working directory, not necessarily the location of `engine.py`.

**Important:** Run the application from the project root so that both storage paths resolve to the same directory. A production-ready implementation should use one shared, absolute storage path.

### Storage behavior

- Uploaded files are written directly into the storage root.
- Folder creation can create nested directories.
- File information and file-name listing can include nested files.
- Folder deletion uses recursive deletion.
- File deletion removes the selected file.
- Existing uploaded filenames are not overwritten by the upload endpoint.

The API does not currently maintain a separate database.

---

# API Reference

All routes below are defined in `main.py`.

Unless otherwise stated, query parameters are required because the route signatures do not provide default values.

## GET `/`

<Badge>HTML response</Badge>

Serves the application's home page.

### Request

```http
GET /
```

### Parameters

None.

### Response

Returns the `index.html` template from:

```text
frontend/template/index.html
```

The response uses `HTMLResponse` through `Jinja2Templates`.

### Example

```bash
curl http://127.0.0.1:8000/
```

### Notes

The route does not pass any additional template context in the supplied implementation. The frontend's actual behavior depends on the HTML, CSS, and JavaScript files in the frontend directory.

---

## GET `/count`

<Badge>Plain-text response</Badge>

Counts files in a specified directory.

### Request

```http
GET /count?path=/storage&reccur=0
```

### Query parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | string | Yes | Directory path passed to the engine after prefixing it with `.`. |
| `reccur` | integer | Yes | Controls whether counting is limited to direct children or includes nested directories. |

### `reccur` values

| Value | Behavior |
|---|---|
| `0` | Counts files directly inside the specified directory. |
| `1` | Counts all files recursively, including nested directories. |

### Example: Count files in one directory

```bash
curl "http://127.0.0.1:8000/count?path=/storage&reccur=0"
```

### Example: Count files recursively

```bash
curl "http://127.0.0.1:8000/count?path=/storage&reccur=1"
```

### Response

The endpoint returns a plain-text representation of the result.

Example:

```text
12
```

The example is illustrative; the actual count depends on the directory contents.

### Implementation details

The route calls:

```python
engine.count_files(f".{path}", reccur)
```

The engine returns:

- An integer count when the directory exists and `reccur` is `0` or `1`.
- `-1` when the supplied directory is not a directory.
- `None` for a recursion value other than `0` or `1`.

The endpoint does not explicitly convert the invalid-directory result into an HTTP error.

**Parameter spelling:** The implemented query parameter is `reccur`, not `recursive`.

---

## GET `/names`

<Badge>JSON response</Badge>

Returns the names/paths of all files under a specified directory, including nested directories.

### Request

```http
GET /names?path=/storage
```

### Query parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | string | Yes | Directory path passed to the engine after prefixing it with `.`. |

### Example

```bash
curl "http://127.0.0.1:8000/names?path=/storage"
```

### Response

Returns a JSON object whose keys are sequential numeric indices beginning at `1`.

Example:

```json
{
  "1": "storage/document.pdf",
  "2": "storage/image.png",
  "3": "storage/reports/annual.txt"
}
```

The actual paths and ordering depend on the filesystem.

### Implementation details

The route calls:

```python
engine.get_file_names_recursive(f".{path}")
```

The engine:

1. Checks whether the supplied path is a directory.
2. Recursively finds files using `rglob("*")`.
3. Excludes directories.
4. Converts file paths to strings.
5. Assigns indices beginning at `1`.

If the directory does not exist, the engine returns `-1`. The route does not translate this result into a 404 response.

**Important:** This endpoint returns paths as generated by the engine, not just the base filenames.

---

## GET `/read`

<badge>File response</badge>

Downloads a file from the storage directory.

### Request

```http
GET /read?path=document.pdf
```

### Query parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | string | Yes | Path joined to the application's storage directory. |

### Example: Download a file in the storage root

```bash
curl -OJ "http://127.0.0.1:8000/read?path=document.pdf"
```

### Example: Download a file in a subdirectory

```bash
curl -OJ "http://127.0.0.1:8000/read?path=reports/annual.pdf"
```

### Successful response

The route returns a `FileResponse`.

The response is configured with:

- The resolved file path.
- The file's base name as the download filename.
- The file suffix as the supplied media type.

The browser or HTTP client can use the response to download the file.

### Error response

If the resolved path does not exist:

```json
{
  "detail": "File not found...."
}
```

HTTP status:

```text
404 Not Found
```

### Implementation details

The route checks:

```python
file_path = STORAGE_DIR / path
```

It then checks `file_path.exists()` before returning the file.

The implementation does not explicitly check `file_path.is_file()` and does not validate that the resolved path remains inside the storage directory.

**Security warning:** Do not expose this endpoint publicly without path traversal protection.

---

## POST `/upload`

<badge color="success">POST</badge> <badge>JSON response</badge>

Uploads a file into the storage root.

### Request

```http
POST /upload
Content-Type: multipart/form-data
```

### Form fields

| Field | Type | Required | Description |
|---|---|---|---|
| `file` | file | Yes | The file to upload. |

The endpoint expects a multipart form field named exactly `file`.

### Example using cURL

```bash
curl -X POST \
  "http://127.0.0.1:8000/upload" \
  -F "file=@document.pdf"
```

### Example using Python

```python
import requests

url = "http://127.0.0.1:8000/upload"

with open("document.pdf", "rb") as file:
    response = requests.post(
        url,
        files={"file": file}
    )

print(response.status_code)
print(response.json())
```

Install the client dependency if needed:

```bash
pip install requests
```

### Successful response

HTTP status:

```text
200 OK
```

Example:

```json
{
  "filename": "document.pdf",
  "size": 20480
}
```

| Field | Type | Description |
|---|---|---|
| `filename` | string | Sanitized base filename saved by the server. |
| `size` | integer | Number of bytes written to disk. |

### Error responses

**400 — Invalid file name**

```json
{
  "detail": "Invalid file name"
}
```

Returned when the sanitized filename is empty.

**409 — File already exists**

```json
{
  "detail": "File already exists"
}
```

Returned when a file with the same destination name already exists in the storage root.

### Implementation details

The route:

1. Receives an `UploadFile`.
2. Normalizes Windows-style backslashes into forward slashes for filename handling.
3. Uses `Path(...).name` to retain only the base filename.
4. Rejects an empty filename.
5. Creates a destination in the storage root.
6. Rejects an existing destination.
7. Copies the uploaded file stream to disk using `shutil.copyfileobj`.
8. Returns the saved filename and file size.

### Upload behavior and limitations

- Uploaded files are saved in the storage root, not in an arbitrary user-selected folder.
- The endpoint does not accept a destination-folder parameter.
- Files with duplicate names are rejected rather than overwritten.
- There is no explicit maximum upload size.
- There is no file extension or MIME-type allowlist.
- There is no authentication or authorization check.
- The endpoint does not implement chunked or resumable uploads.

---

## GET `/create_folder`

<badge>Redirect or plain-text response</badge>

Creates a directory inside the storage directory.

### Request

```http
GET /create_folder?path=documents
```

### Query parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | string | Yes | Folder path to create. Nested folder names are separated by `/`. |

### Example: Create a folder

```bash
curl -i "http://127.0.0.1:8000/create_folder?path=documents"
```

### Example: Create nested folders

```bash
curl -i "http://127.0.0.1:8000/create_folder?path=documents/reports/2026"
```

### Successful behavior

The engine uses:

```python
folder.mkdir(parents=True, exist_ok=True)
```

Therefore:

- Missing parent directories are created.
- An already-existing directory is accepted.
- The operation is performed beneath the engine's configured storage path.

The route returns a redirect to:

```text
/
```

### Error response

If the engine rejects the folder name, the route raises:

```json
{
  "detail": "Invalid Folder Name"
}
```

HTTP status:

```text
410 Gone
```

### Implementation details

The engine splits the path using `/` and validates each component separately.

See [Folder Name Validation](#folder-name-validation) for the exact rules.

**Note:** The route uses HTTP GET for a filesystem-changing operation. A POST method would be more appropriate for a production API.

---

## GET `/file_info`

<badge>JSON response</badge>

Returns metadata for every file inside a specified storage folder, including nested folders.

### Request

```http
GET /file_info?path=documents
```

### Query parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | string | Yes | Folder path relative to the engine's storage directory. |

### Example

```bash
curl "http://127.0.0.1:8000/file_info?path=documents"
```

### Successful response

Returns a JSON array.

Example:

```json
[
  {
    "name": "report.pdf",
    "path": "storage/documents/report.pdf",
    "date_modified": "2026-12-24 18:30:00",
    "size": 20480
  },
  {
    "name": "summary.txt",
    "path": "storage/documents/archive/summary.txt",
    "date_modified": "2026-12-24 19:00:00",
    "size": 1024
  }
]
```

The values above are illustrative.

### Response fields

| Field | Type | Description |
|---|---|---|
| `name` | string | Base filename. |
| `path` | string | Filesystem path returned by `str(file)`. |
| `date_modified` | string | Local filesystem modification time formatted as `YYYY-MM-DD HH:MM:SS`. |
| `size` | integer | File size in bytes. |

### Error response

If the folder does not exist:

```json
{
  "detail": "This folder does not exist"
}
```

HTTP status:

```text
404 Not Found
```

### Implementation details

The engine:

1. Joins the supplied path to its storage directory.
2. Checks that the result is a directory.
3. Recursively iterates through the directory using `rglob("*")`.
4. Includes regular files.
5. Reads filesystem metadata with `stat()`.
6. Returns a list of metadata dictionaries.

An existing empty folder produces an empty JSON array:

```json
[]
```

---

## GET `/delete_file`

<badge color="danger">Destructive operation</badge>

Deletes a file from the storage directory.

### Request

```http
GET /delete_file?path=document.pdf
```

### Query parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | string | Yes | File path relative to the engine's storage directory. |

### Example

```bash
curl -i "http://127.0.0.1:8000/delete_file?path=document.pdf"
```

### Successful behavior

The engine checks whether the path identifies a file.

If it does:

1. The file is deleted with `unlink()`.
2. The engine returns `0`.
3. The route redirects the client to `/`.

### Missing-file behavior

The engine returns `-1` if the target is not a file.

**Implementation bug:** The route constructs an `HTTPException` when the result is `-1` but does not use `raise`. Consequently, the intended 404 is not actually returned. The route can instead complete with a `null` response and a successful HTTP status.

The intended error is:

```json
{
  "detail": "File not foud"
}
```

with HTTP status `404`, but this is not the actual behavior of the supplied implementation.

---

## GET `/delete_folder`

<badge color="danger">Destructive operation</badge>

Deletes a folder and all its contents recursively.

### Request

```http
GET /delete_folder?path=documents
```

### Query parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `path` | string | Yes | Folder path relative to the engine's storage directory. |

### Example

```bash
curl -i "http://127.0.0.1:8000/delete_folder?path=documents"
```

### Successful response

Example:

```text
documents DELETED SUCCESSFULLY!!!
```

The response is plain text.

The engine uses:

```python
shutil.rmtree(fldr)
```

This removes the target folder and its contents recursively.

### Missing-folder behavior

The engine returns `-1` if the target is not a directory.

**Implementation bug:** As with `/delete_file`, the route constructs an `HTTPException` without raising it. The intended 404 is therefore not actually returned.

The intended error is:

```json
{
  "detail": "Folder not foud"
}
```

with HTTP status `404`, but the current implementation may return `null` with a successful HTTP status instead.

### Important warning

This operation is recursive and destructive. Deleting a folder removes all files and subdirectories beneath it. There is no recycle bin or recovery mechanism implemented in the supplied code.

---

# Folder Name Validation

The engine implements folder-name validation in:

```python
is_valid_folder_name(name: str)
```

A folder name is rejected if any of the following conditions apply:

| Rule | Example rejected |
|---|---|
| The name is empty | `""` |
| The name exceeds 255 characters | A name containing more than 255 characters |
| The name is `.` or `..` | `.` |
| The name contains forbidden characters | `reports?`, `a/b`, `a:b` |
| The name ends with a space | `reports ` |
| The name ends with a period | `reports.` |
| The name uses a reserved Windows device name | `CON`, `NUL`, `COM1` |

### Forbidden characters

The regular expression rejects:

```text
< > : " / \ | ? *
```

It also rejects control characters in the range:

```text
\x00-\x1f
```

### Reserved names

The following names are reserved:

```text
CON
PRN
AUX
NUL
COM1 through COM9
LPT1 through LPT9
```

The check is case-insensitive and also checks the portion before the first period. For example, `CON.txt` is rejected.

### Nested folders

The folder creation function splits the supplied path on `/` and validates each component independently.

For example:

```text
documents/reports/2026
```

is processed as three folder names:

```text
documents
reports
2026
```

If any component is invalid, folder creation is rejected.

**Scope of validation:** This validator is used by the folder-creation function. It is not a general-purpose path security validator for file downloads, file metadata, uploads, or deletion endpoints.

---

# Response and Error Reference

The following table summarizes the responses implemented or implied by the supplied code.

| Endpoint | Condition | Result |
|---|---|---|
| `GET /` | Normal request | HTML template response |
| `GET /count` | Valid directory and recursion value | Plain-text integer |
| `GET /count` | Invalid directory | Plain-text representation of `-1` |
| `GET /count` | Unsupported recursion value | Potential `None` response |
| `GET /names` | Valid directory | JSON object of indexed file paths |
| `GET /names` | Invalid directory | JSON representation of `-1` |
| `GET /read` | File path exists | File download |
| `GET /read` | Path does not exist | 404 |
| `POST /upload` | Upload succeeds | JSON filename and size |
| `POST /upload` | Empty sanitized filename | 400 |
| `POST /upload` | Duplicate filename | 409 |
| `GET /create_folder` | Folder created or already exists | Redirect to `/` |
| `GET /create_folder` | Invalid folder name | 410 |
| `GET /file_info` | Folder exists | JSON metadata array |
| `GET /file_info` | Folder does not exist | 404 |
| `GET /delete_file` | File deleted | Redirect to `/` |
| `GET /delete_file` | Target is not a file | Intended 404 is not raised |
| `GET /delete_folder` | Folder deleted | Plain-text success message |
| `GET /delete_folder` | Target is not a directory | Intended 404 is not raised |

### FastAPI validation errors

Because the route parameters are declared as required typed parameters, FastAPI performs request validation.

For example, omitting `path` or providing a non-integer `reccur` value will normally produce a `422 Unprocessable Entity` response.

---

# Example Workflows

The examples below assume the API is running at:

```text
http://127.0.0.1:8000
```

## Workflow 1: Upload a file

```bash
curl -X POST \
  "http://127.0.0.1:8000/upload" \
  -F "file=@document.pdf"
```

The file is stored at:

```text
storage/document.pdf
```

## Workflow 2: Create a folder

```bash
curl -i \
  "http://127.0.0.1:8000/create_folder?path=documents"
```

## Workflow 3: Inspect folder contents

```bash
curl \
  "http://127.0.0.1:8000/file_info?path=documents"
```

## Workflow 4: List all file paths

```bash
curl \
  "http://127.0.0.1:8000/names?path=/storage"
```

## Workflow 5: Count files recursively

```bash
curl \
  "http://127.0.0.1:8000/count?path=/storage&reccur=1"
```

## Workflow 6: Download a file

```bash
curl -OJ \
  "http://127.0.0.1:8000/read?path=document.pdf"
```

## Workflow 7: Delete a file

```bash
curl -i \
  "http://127.0.0.1:8000/delete_file?path=document.pdf"
```

## Workflow 8: Delete a folder

```bash
curl -i \
  "http://127.0.0.1:8000/delete_folder?path=documents"
```

---

# Engine Module Reference

This section documents the functions in `engine.py`.

## `count_files(path, reccur=0)`

Counts files in a directory.

**Arguments:**

- `path`: Directory path.
- `reccur`: `0` for direct files, `1` for recursive files.

**Returns:**

- Integer count for supported recursion values and valid directories.
- `-1` if the path is not a directory.
- `None` for unsupported recursion values.

## `get_file_names_recursive(path)`

Retrieves all file paths beneath a directory recursively.

**Argument:**

- `path`: Directory path.

**Returns:**

- Dictionary with one-based numeric indices as keys and file paths as values.
- `-1` if the path is not a directory.

## `get_file_info(path)`

Collects metadata for every file beneath a storage folder.

**Argument:**

- `path`: Folder path relative to `engine.STORAGE_DIR`.

**Returns:**

A list of dictionaries containing:

- `name`
- `path`
- `date_modified`
- `size`

Returns `-1` when the folder does not exist or is not a directory.

## `is_valid_folder_name(name)`

Checks whether a folder-name component satisfies the validation rules described above.

**Argument:**

- `name`: One folder-name component.

**Returns:**

- `True` if valid.
- `False` if invalid.

## `create_folder(path)`

Creates a folder or nested folder structure under the engine's storage directory.

**Argument:**

- `path`: Folder path, with components separated by `/`.

**Returns:**

- `1` if any folder-name component is invalid.
- The created `Path` object otherwise.

Existing directories are accepted because `exist_ok=True` is used.

## `delete_file(path)`

Deletes a file under the engine's storage directory.

**Argument:**

- `path`: File path relative to the storage directory.

**Returns:**

- `0` if the file is deleted.
- `-1` if the target is not a file.

## `delete_folder(folder)`

Recursively deletes a directory under the engine's storage directory.

**Argument:**

- `folder`: Folder path relative to the storage directory.

**Returns:**

- `None` after successful deletion.
- `-1` if the target is not a directory.

---

# Important Implementation Details

These details are particularly relevant when integrating with the API.

1. **Different path conventions are used.** `/count` and `/names` prefix the supplied path with `.`, whereas `/read` uses the `STORAGE_DIR` declared in `main.py`. The metadata and deletion operations use the engine's own storage path.

2. **The upload destination is fixed.** The upload endpoint saves files directly into the storage root. It does not create or select a subdirectory.

3. **File listing is recursive.** `/names` and `/file_info` include files from nested directories.

4. **The count endpoint is not automatically recursive.** It requires `reccur=1` for recursive counting.

5. **File metadata uses local time.** Modification timestamps are formatted using `datetime.fromtimestamp()`.

6. **Folder deletion is recursive.** All nested contents are deleted by `shutil.rmtree()`.

7. **Duplicate upload detection only checks the destination filename.** It does not compare file contents.

8. **Folder validation is not applied to all path parameters.** Do not interpret it as protection against path traversal in the other endpoints.

9. **Some missing-resource errors are not raised.** The two deletion routes construct exceptions without raising them.

10. **The API currently uses GET for state-changing operations.** Folder creation and deletion should be moved to appropriate HTTP methods before public deployment.

---

# Security Considerations

The supplied implementation is a basic filesystem API, not a hardened public file-storage service.

Before exposing it to the internet or an untrusted network, address the following issues.

## 1. Path traversal

Several endpoints join client-controlled paths to filesystem directories without resolving the final path and verifying that it remains inside the intended storage root.

A malicious path may attempt to access files outside the storage directory.

**Recommended fix:** Resolve the target path and verify that it is contained within the resolved storage root before performing any read, write, or delete operation.

## 2. No authentication

Anyone able to reach the API can potentially use its file-management endpoints.

**Recommended fix:** Add authentication and authorization. Restrict destructive operations to authorized users.

## 3. No upload size limit

The upload endpoint copies the complete uploaded stream to disk and does not implement an application-level size limit.

**Recommended fix:** Enforce upload limits, validate file types where appropriate, and consider streaming large uploads safely.

## 4. Destructive GET endpoints

`/delete_file`, `/delete_folder`, and `/create_folder` use GET requests.

GET requests can be triggered by browser navigation, crawlers, prefetching, or other automated systems.

**Recommended fix:**

- Use POST for creation.
- Use DELETE for deletion.
- Add CSRF protection where browser cookie authentication is used.

## 5. Recursive deletion

The folder deletion function uses `shutil.rmtree()`.

A path-validation failure can have serious consequences.

**Recommended fix:** Enforce strict path containment, reject storage-root deletion, and consider a confirmation or recovery mechanism.

## 6. File overwrite and collision handling

The upload endpoint checks whether a destination exists before writing it. This does not provide a complete concurrency-safe reservation mechanism.

**Recommended fix:** Use exclusive file creation or another atomic naming strategy.

## 7. MIME type handling

The download endpoint passes the file suffix as the `media_type` argument.

A suffix such as `.pdf` is not necessarily a valid MIME type.

**Recommended fix:** Determine MIME types using a trusted mapping or Python's `mimetypes` module.

## 8. Resource limits and operational controls

There are no explicit rate limits, quotas, monitoring, or per-user storage restrictions in the supplied source.

**Recommended fix:** Add operational limits and logging before production use.

---

# Known Limitations and Recommended Fixes

The following are observations from the current source, not claims that these fixes have already been applied.

| Priority | Current issue | Recommended improvement |
|---|---|---|
| Critical | Client-controlled paths are not consistently restricted to storage. | Implement resolved-path containment checks for every filesystem endpoint. |
| Critical | No authentication or authorization. | Protect file operations with an authentication system. |
| High | Deletion routes do not raise their intended 404 exceptions. | Replace `HTTPException(...)` with `raise HTTPException(...)`. |
| High | Engine and application storage paths can resolve differently. | Use one shared absolute storage path. |
| High | GET requests perform destructive operations. | Use POST and DELETE methods appropriately. |
| High | No upload size restriction. | Add upload limits and request-size controls. |
| Medium | File extension is passed as the download media type. | Resolve the correct MIME type. |
| Medium | `/count` and `/names` use inconsistent path conventions with other routes. | Standardize path handling. |
| Medium | Unsupported `reccur` values are not handled explicitly. | Return a clear 400 or 422 response. |
| Medium | Missing-directory handling in `/count` and `/names` is inconsistent. | Return structured HTTP errors. |
| Medium | Upload collision checking is not atomic. | Use exclusive creation or unique stored filenames. |
| Low | Query parameter name `reccur` is misspelled. | Consider renaming it to `recursive`, while maintaining compatibility if needed. |
| Low | Error messages contain spelling mistakes. | Standardize error messages. |

---

# Troubleshooting

## `ModuleNotFoundError: No module named 'fastapi'`

Install the dependencies:

```bash
pip install fastapi uvicorn jinja2 python-multipart
```

## `ModuleNotFoundError: No module named 'engine'`

Ensure that:

- `engine.py` exists.
- It is in the same directory as `main.py`.
- You are running Uvicorn with the correct project directory.

## Static directory or template errors

The application expects:

```text
frontend/static/
frontend/template/index.html
```

Create these directories and provide the template before using the home page.

## Uploaded files are not appearing in the expected directory

Check the current working directory.

`main.py` uses an absolute path based on its own location, while `engine.py` uses `Path("./storage")`.

Run the server from the project root or update the engine to share the application's absolute storage path.

## Upload returns 409

A file with the same base filename already exists in the storage root.

The current implementation does not overwrite existing files.

## Folder creation returns 410

Check the folder-name validation rules. The path may contain a forbidden character, a reserved name, an empty component, or a component ending in a space or period.

## Missing files or folders do not return the expected 404

The deletion endpoints currently construct `HTTPException` objects without raising them. This is a known implementation bug.

---

# License

No license information was included in the supplied source files.

Add a license file and update this section before distributing the project if you intend to grant others permission to use, modify, or redistribute it.

---

## Final Notes

This project provides a straightforward foundation for a local file-management service. Its current feature set covers the essential filesystem operations, but it should be treated as a development-stage implementation until path security, access control, error handling, and storage-path consistency are addressed.

For the most accurate view of the current API, refer to the source files:

- `main.py` — HTTP routes and application configuration.
- `engine.py` — filesystem operations and folder-name validation.
