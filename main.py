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

def is_safe_path(target_path:str):
    initial = target_path[0] + target_path[1]
    if "." in initial or ".." in initial:
        raise HTTPException(status_code=404, detail="Path not found")
    else:
        return 0

# serves home page
@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(
        request=request, name="index.html")

#returns No of files
@app.get("/count", response_class=PlainTextResponse)
def number_of_files(path:str , reccur:int):
    is_safe_path(path)
    status = engine.count_files(f".{path}",reccur)
    if status == -1:
        raise HTTPException(status_code=404, detail="Folder not found")
    else:
        return str(status)

@app.get("/names", response_class=JSONResponse)
def names_of_files(path:str):
    is_safe_path(path)
    response = engine.get_file_names_recursive(f".{path}")
    if response == -1:
        raise HTTPException(status_code=404, detail="Folder not found")
    else:
        return response

#serves files for download
@app.get("/read", response_class=FileResponse)
def show_file(path:str):
    is_safe_path(path)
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
    is_safe_path(path)
    result = engine.create_folder(path)
    if result == 1:
        raise HTTPException(status_code=410 ,detail="Invalid Folder Name")
    else:
        return RedirectResponse(url="/")

#provide file info
@app.get("/file_info", response_class=JSONResponse)
def file_info(path:str):
    '''(str FolderName) -> JSON files_info'''
    is_safe_path(path)
    result = engine.get_file_info(f".{path}")
    if result == -1:
        raise HTTPException(status_code=404, detail="This folder does not exist" )
    else:
        return result

#!!!!!!!delete file!!!!!!!!!
@app.get("/delete_file", response_class=PlainTextResponse)
def del_file(path:str):
    is_safe_path(path)
    status = engine.delete_file(path)
    if status == -1:
        HTTPException(status_code=404, detail="File not foud")
    else:
        return RedirectResponse(url="/")

#!!!!delete Folder!!!!!!
@app.get("/delete_folder", response_class=PlainTextResponse)
def del_folder(path:str):
    is_safe_path(path)
    status = engine.delete_folder(path)
    if status == -1:
        HTTPException(status_code=404, detail="Folder not foud")
    else:
        return f'''{path.split("//").pop()} DELETED SUCCESSFULLY!!!'''


# Copy file from src -> to dest
@app.get("/copy_file",response_class=PlainTextResponse)
def copy_file(src:str, dest:str):
    if not src or not dest:
        raise HTTPException(status_code=400, detail="destination or source missing")
    is_safe_path(src)
    is_safe_path(dest)
    response = engine.copy_file(source=src.removeprefix('/'), destination=dest.removeprefix('/'))
    if response == -1:
        raise HTTPException(status_code=500, detail="Forbidden path access denied")
    if response == -2:
        raise HTTPException(status_code=404, detail="File not found")
    if response == 0:
        return 'Copying File success full'
    else:
        raise HTTPException(status_code=201, detail="Unknown error occured")

# move file from src -> to dest
@app.get("/move_file",response_class=PlainTextResponse)
def move_file(src:str, dest:str):
    if not src or not dest:
        raise HTTPException(status_code=400, detail="destination or source missing")
    is_safe_path(src)
    is_safe_path(dest)
    response = engine.move_file(source=src.removeprefix('/'), destination=dest.removeprefix('/'))
    if response == -1:
        raise HTTPException(status_code=500, detail="Forbidden path access denied")
    if response == -2:
        raise HTTPException(status_code=404, detail="File not found")
    if response == 0:
        return 'moving File success full'
    else:
        raise HTTPException(status_code=201, detail="Unknown error occured")
