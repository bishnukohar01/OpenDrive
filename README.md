# OpenDrive

OpenDrive is a lightweight, self-hosted file browser built with FastAPI. It serves a browser UI for managing files in a local `storage/` directory and also exposes HTTP endpoints for file and folder operations.

The project is intended for local development or a trusted private network. It does not currently provide authentication or authorization.

## Features

- Browse folders and files in a responsive browser interface
- Upload one or more files through the picker or drag-and-drop
- Create folders
- Download files
- Copy or move files between folders
- Rename files by moving them to a new name
- Delete files and folders
- Search files by name
- View file size and modification time
- Inspect and recursively list files through the HTTP API
- Protect filesystem operations from path traversal and symlink escapes

## Technology

- Python 3.14 or newer
- FastAPI and Starlette
- Jinja2 templates
- Uvicorn
- Vanilla HTML, CSS, and JavaScript
- `uv` for dependency and environment management

The project configuration is in [`pyproject.toml`](pyproject.toml), with a locked dependency set in [`uv.lock`](uv.lock).

## Project Structure

```text
OpenDrive/
├── main.py                  # FastAPI application and HTTP routes
├── engine/
│   └── engine.py            # Filesystem operations and name validation
├── frontend/
│   ├── template/
│   │   └── index.html       # Browser UI template
│   └── static/
│       ├── css/style.css    # UI styling
│       └── js/script.js     # Browser behavior and API calls
├── storage/                 # Runtime file storage
├── pyproject.toml           # Project metadata and dependencies
├── uv.lock                  # Locked dependencies
├── requirements.txt         # Pip-compatible dependency snapshot
├── sftp_server.py           # Placeholder entry point
└── src/OpenDrive/__init__.py # Placeholder package initializer
```

The browser UI is the primary interface. `main.py` delegates filesystem work to `engine/engine.py`.

## Requirements

- Python 3.14+
- [`uv`](https://docs.astral.sh/uv/) recommended
- A browser for the UI

## Installation

From the project root:

```powershell
uv sync
```

This creates the project environment and installs the dependencies from `pyproject.toml` and `uv.lock`.

To use pip instead:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Running the Application

With `uv`:

```powershell
uv run uvicorn main:app --reload
```

Or, after activating a virtual environment:

```powershell
uvicorn main:app --reload
```

Open:

```text
http://127.0.0.1:8000
```

FastAPI's interactive documentation is available at:

```text
http://127.0.0.1:8000/docs
```

Run the server from the repository root so that the relative frontend and storage paths resolve correctly.

## Browser UI Behavior

The UI uses `storage/` as its root and displays folders and files in the current directory.

- **Upload files:** select files, or drag and drop files onto the main panel.
- **New folder:** creates a folder beneath the current folder.
- **Search:** searches the recursively loaded file list by filename.
- **Download:** downloads a file through `/api/read`.
- **Copy / Move or rename:** uses a destination-folder and name dialog.
- **Delete:** asks for confirmation before deleting.
- **Refresh:** reloads the current storage view.

The upload endpoint only writes to the storage root, so the UI uploads nested files
under a generated top-level temporary name and then moves them to the requested
folder. The temporary file is removed if the move fails.

## Storage

Runtime files are stored in:

```text
storage/
```

The directory is created automatically when `main.py` starts. Files and folders are local to the server process and are not synchronized to an external service.

The engine resolves paths under `storage/` and rejects paths outside it. It also resolves symlinks before allowing filesystem operations.

## HTTP API

All paths are query parameters. The browser UI uses paths relative to `storage/`
for reads, deletes, uploads, and folder creation. Copy/move requests use paths
that include `storage`.

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/` | Render the browser UI |
| `GET` | `/api/count?path=/storage&reccur=0` | Count direct files (`0`) or recursive files (`1`) |
| `GET` | `/api/names?path=/storage` | Return recursive file paths as an indexed JSON object |
| `GET` | `/api/read?path=file.txt` | Download a file from `storage/` |
| `POST` | `/api/upload` | Upload a multipart file to the storage root |
| `POST` | `/api/create_folder?path=folder` | Create a folder, including missing parents |
| `GET` | `/api/file_info?path=/storage` | Return recursive file metadata |
| `GET` | `/api/folders?path=/storage` | Return recursive folder paths relative to the requested folder |
| `DELETE` | `/api/delete_file?path=file.txt` | Delete a file |
| `DELETE` | `/api/delete_folder?path=folder` | Recursively delete a folder |
| `POST` | `/api/copy_file?src=/storage/a.txt&dest=/storage/folder/a.txt` | Copy a file |
| `POST` | `/api/move_file?src=/storage/a.txt&dest=/storage/folder/a.txt` | Move or rename a file |

### Response Examples

`GET /api/file_info?path=/storage` returns an array:

```json
[
  {
    "name": "example.txt",
    "path": "storage/example.txt",
    "date_modified": "2026-12-28 22:19:41",
    "size": 123
  }
]
```

`GET /api/folders?path=/storage` returns paths relative to the requested folder:

```json
["documents", "documents/archive"]
```

`POST /api/upload` expects a multipart field named `file` and returns:

```json
{
  "filename": "example.txt",
  "size": 123
}
```

The upload endpoint rejects an existing top-level filename with HTTP `409`.

## Folder Name Rules

Folder creation validates each path component:

- Names cannot be empty, `"."`, or `".."`.
- Names cannot exceed 255 characters.
- Windows-forbidden characters are rejected: `< > : " / \ | ? *` and control characters.
- Names cannot end with a space or period.
- Reserved Windows names such as `CON`, `PRN`, `AUX`, `NUL`, `COM1`–`COM9`, and `LPT1`–`LPT9` are rejected.

The browser UI applies basic forbidden-character and trailing-name checks before
creating folders or relocating files.

## Current Limitations

- There is no authentication, authorization, account system, or per-user storage.
- The server is not hardened for public internet exposure.
- Uploads have no configured maximum size.
- `/api/delete_file` and `/api/delete_folder` use `DELETE`; destructive operations should not be invoked by crawlers or untrusted clients.
- `/api/delete_folder` recursively removes everything inside the target folder.
- `/api/upload` writes only to the storage root.
- Copy and move operations are file-only; they do not copy or move folders.
- The API uses path conventions that differ between endpoints. Use the browser UI or `/docs` to confirm the required format. Copy/move callers must include `storage` in their source and destination paths, while deletes and reads use storage-relative paths.
- `sftp_server.py` and `src/OpenDrive/__init__.py` are placeholders and are not integrated with the web application.

## Development Notes

- `main.py` mounts `/static` and renders `frontend/template/index.html`.
- `engine/engine.py` uses `Path("./storage").resolve()` as its storage root.
- `main.py` checks paths with `safe_path()` before passing them to the engine.
- `engine.py` validates folder names and uses `shutil` for recursive deletion, copy, and move operations.
- The browser UI is plain JavaScript with no frontend build step.

## License

This project is licensed under the MIT License.
See the [LICENSE](LICENSE) file for details.
