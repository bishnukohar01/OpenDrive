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

#returns No of files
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

#recive and store file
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

# create folder 
@app.get("/create_folder", response_class=PlainTextResponse)
def make_folder(path:str):
    result = engine.create_folder(path)
    if result == 1:
        raise HTTPException(status_code=410 ,detail="Invalid Folder Name")
    else:
        return RedirectResponse(url="/")

#provide file info
@app.get("/file_info", response_class=JSONResponse)
def file_info(path:str):
    '''(str FolderName) -> JSON files_info'''
    result = engine.get_file_info(path)
    if result == -1:
        raise HTTPException(status_code=404, detail="This folder does not exist" )
    else:
        return result

#!!!!!!!delete file!!!!!!!!!
@app.get("/delete_file", response_class=PlainTextResponse)
def del_file(path:str):
    status = engine.delete_file(path)
    if status == -1:
        HTTPException(status_code=404, detail="File not foud")
    else:
        return RedirectResponse(url="/")

#!!!!delete Folder!!!!!!
@app.get("/delete_folder", response_class=PlainTextResponse)
def del_folder(path:str):
    status = engine.delete_folder(path)
    if status == -1:
        HTTPException(status_code=404, detail="Folder not foud")
    else:
        return f'''{path.split("//").pop()} DELETED SUCCESSFULLY!!!'''


