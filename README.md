# Python NAS

A small hybrid NAS starter project with:

- FastAPI for browser-based file listing, uploads, and downloads.
- AsyncSSH for SFTP access.
- One shared `storage/` directory for both services.

## Project structure

```text
.
|-- engine/
|   |-- __pycache__/
|   `-- engine.py
|-- frontend/
|   |-- static/
|   |   |-- css/
|   |   |   `-- style.css
|   |   `-- js/
|   |       `-- script.js
|   `-- template/
|       `-- index.html
|-- keys/
|   `-- .gitkeep
|-- src/
|   `-- python_nas/
|       `-- __init__.py
|-- storage/
|   |-- documents/
|   |   `-- cv.docx
|   |-- image/
|   |-- .gitkeep
|   |-- 2.txt
|   `-- server.py
|-- .gitignore
|-- .python-version
|-- main.py
|-- pyproject.toml
|-- README.md
|-- requirements.txt
|-- sftp_server.py
`-- uv.lock
```

## Requirements



## Generate the SFTP host key


## Run the HTTP server


## Run the SFTP server


## Security notes

This is a learning starter, not a production-ready NAS.

- The HTTP endpoints currently have no authentication. Keep the HTTP server on a trusted network until authentication and authorization are added.
- Use a firewall to restrict access to the required ports.
- Use a strong unique SFTP password. Prefer SSH public-key authentication for a hardened deployment.
- Add upload size limits, per-user storage permissions, audit logging, and backups before relying on this for important data.
- Do not expose these ports directly to the public internet.
