# Fast api imports
from fastapi import FastAPI, Request, HTTPException, File, UploadFile
from fastapi.responses import HTMLResponse, FileResponse, PlainTextResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import shutil
from pathlib import Path

#Actual Drive program
from engine import engine

app = FastAPI()

app.mount("/static", StaticFiles(directory="./frontend/static"), name="static")
templates = Jinja2Templates(directory="./frontend/template")

#Directories
BASE_DIR = Path(__file__).resolve().parent
STORAGE_DIR = BASE_DIR / "storage"
STORAGE_DIR.mkdir(exist_ok=True)

def safe_path(candidate: Path, allow_root: bool = False) -> str:
    """Resolve ".." and symlinks, then require the result to be inside storage."""
    try:
        resolved = candidate.resolve()
    except (OSError, ValueError, RuntimeError):
        raise HTTPException(status_code=403, detail="Forbidden path")
    root = STORAGE_DIR.resolve()
    if not resolved.is_relative_to(root) or (resolved == root and not allow_root):
        raise HTTPException(status_code=403, detail="Forbidden path")
    return str(resolved)

# serves home page
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html")

#returns No of files
@app.get("/api/count", response_class=PlainTextResponse)
def number_of_files(path:str , reccur:int):
    status = engine.count_files(safe_path(Path(f".{path}"), allow_root=True), reccur)
    if status == -1:
        raise HTTPException(status_code=404, detail="Folder not found")
    else:
        return str(status)

@app.get("/api/names", response_class=JSONResponse)
def names_of_files(path:str):
    safe_path(Path(f".{path}"), allow_root=True)  # check only
    response = engine.get_file_names_recursive(f".{path}")  # keeps returned paths relative
    if response == -1:
        raise HTTPException(status_code=404, detail="Folder not found")
    else:
        return response

#serves files for download
@app.get("/api/read", response_class=FileResponse)
def show_file(path:str):
    file_path = Path(safe_path(STORAGE_DIR / path))
    if file_path.is_file():
        return FileResponse(path=file_path, filename=file_path.name, media_type=file_path.suffix)
    else:
        raise HTTPException(status_code=404, detail="File not found....")

#recive and store file
@app.post("/api/upload")
def upload_file(file: UploadFile = File(...)):
    filename = Path(file.filename.replace("\\", "/")).name
    if not filename:
        raise HTTPException(status_code=400, detail="Invalid file name")

    dest = STORAGE_DIR / filename
    if dest.exists():
        raise HTTPException(status_code=409, detail="File already exists")

    with dest.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    return {"filename": filename, "size": dest.stat().st_size}

# create folder 
@app.post("/api/create_folder", response_class=PlainTextResponse)
def make_folder(path:str):
    safe_path(STORAGE_DIR / path)
    result = engine.create_folder(path)
    if result == 1:
        raise HTTPException(status_code=410 ,detail="Invalid Folder Name")
    else:
        return "Folder created successfully"

#provide file info
@app.get("/api/file_info", response_class=JSONResponse)
def file_info(path:str):
    '''(str FolderName) -> JSON files_info'''
    safe_path(Path(f".{path}"), allow_root=True)  # check only
    result = engine.get_file_info(f".{path}")  # keeps returned paths relative
    if result == -1:
        raise HTTPException(status_code=404, detail="This folder does not exist" )
    else:
        return result

#provide folder names, including empty folders
@app.get("/api/folders", response_class=JSONResponse)
def folder_names(path:str):
    safe_path(Path(f".{path}"), allow_root=True)
    result = engine.get_folder_names(f".{path}")
    if result == -1:
        raise HTTPException(status_code=404, detail="This folder does not exist")
    return result

#!!!!!!!delete file!!!!!!!!!
@app.delete("/api/delete_file", response_class=PlainTextResponse)
def del_file(path:str):
    status = engine.delete_file(safe_path(STORAGE_DIR / path))
    if status == -1:
        raise HTTPException(status_code=404, detail="File not found")
    else:
        return "File deleted successfully"

#!!!!delete Folder!!!!!!
@app.delete("/api/delete_folder", response_class=PlainTextResponse)
def del_folder(path:str):
    status = engine.delete_folder(safe_path(STORAGE_DIR / path))
    if status == -1:
        raise HTTPException(status_code=404, detail="Folder not found")
    else:
        return f"{Path(path).name} DELETED SUCCESSFULLY!!!"


# Copy file from src -> to dest
@app.post("/api/copy_file",response_class=PlainTextResponse)
def copy_file(src:str, dest:str):
    if not src or not dest:
        raise HTTPException(status_code=400, detail="destination or source missing")
    src = safe_path(Path(src.removeprefix('/')))
    dest = safe_path(Path(dest.removeprefix('/')))
    response = engine.copy_file(source=src, destination=dest)
    if response == -1:
        raise HTTPException(status_code=500, detail="Forbidden path access denied")
    if response == -2:
        raise HTTPException(status_code=404, detail="File not found")
    if response == 0:
        return 'Copying File success full'
    else:
        raise HTTPException(status_code=201, detail="Unknown error occured")

# move file from src -> to dest
@app.post("/api/move_file",response_class=PlainTextResponse)
def move_file(src:str, dest:str):
    if not src or not dest:
        raise HTTPException(status_code=400, detail="destination or source missing")
    src = safe_path(Path(src.removeprefix('/')))
    dest = safe_path(Path(dest.removeprefix('/')))
    response = engine.move_file(source=src, destination=dest)
    if response == -1:
        raise HTTPException(status_code=500, detail="Forbidden path access denied")
    if response == -2:
        raise HTTPException(status_code=404, detail="File not found")
    if response == 0:
        return 'moving File success full'
    else:
        raise HTTPException(status_code=201, detail="Unknown error occured")