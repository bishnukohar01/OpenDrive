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

# serves home page
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html")

#serves Drive data
@app.get("/count", response_class=PlainTextResponse)
def number_of_files(path:str , reccur:int):
    return f"{engine.count_files(f".{path}",reccur)}"

@app.get("/names", response_class=JSONResponse)
def names_of_files(path:str):
    return engine.get_file_names_recursive(f".{path}")

#serves files for download
@app.get("/read", response_class=FileResponse)
def show_file(path:str):
    file_path = STORAGE_DIR / path
    if file_path.exists():
        return FileResponse(path=file_path, filename=file_path.name, media_type=file_path.suffix)
    else:
        raise HTTPException(status_code=404, detail="File not found....")

#recive file
@app.post("/upload")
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

@app.get("/create_folder", response_class=PlainTextResponse)
def make_folder(path:str):
    result = engine.create_folder(path)
    if result == 1:
        raise HTTPException(status_code=410 ,detail="Invalid Folder Name")
    else:
        return RedirectResponse(url="/")



