from pathlib import Path
from datetime import datetime
import re
import shutil

STORAGE_DIR = Path("./storage")

RESERVED = {"CON", "PRN", "AUX", "NUL",
            *(f"COM{i}" for i in range(1, 10)),
            *(f"LPT{i}" for i in range(1, 10))}



def count_files(path:str, reccur=0):
    '''(Path,reccur)->int Number of files'''
    folder = Path(path)

    if not folder.is_dir():
        return -1
    if reccur == 0:
        return sum(1 for f in folder.iterdir() if f.is_file())
    if reccur == 1:
        return sum(1 for f in folder.rglob("*") if f.is_file())

def get_file_names_recursive(path):
    '''(path)-> dict {index:File Name}'''
    folder = Path(path)

    if not folder.is_dir():
        return -1

    items = [str(f) for f in folder.rglob("*") if f.is_file()]
    
    return {i: value for i, value in enumerate(items, start=1)}


def get_file_info(path:str):
    '''(str Path)-> dict {name:str,path:str,datemodified:str,size:str}'''
    folder = STORAGE_DIR / path

    if not folder.is_dir():
        return -1

    files = []

    for file in folder.rglob("*"):
        if file.is_file():
            stat = file.stat()

            files.append({
                "name": file.name,
                "path": str(file),
                "date_modified": datetime.fromtimestamp(
                    stat.st_mtime
                ).strftime("%Y-%m-%d %H:%M:%S"),
                "size": stat.st_size
            })

    return files

def is_valid_folder_name(name:str):
    '''(str FolderName)-> bool isValidFolderName'''
    if not name or len(name) > 255:
        return False
    if name in (".", ".."):
        return False
    if re.search(r'[<>:"/\\|?*\x00-\x1f]', name):   # forbidden characters
        return False
    if name.endswith((" ", ".")):
        return False
    if name.split(".")[0].rstrip().upper() in RESERVED:  # e.g. CON, nul.txt
        return False
    return True


def create_folder(path: str):
    '''(str FolderPath)->(Path NewFolder)'''
    parts = path.split("/")
    if not all(is_valid_folder_name(part) for part in parts):
        return 1
    folder = STORAGE_DIR.joinpath(*parts)
    folder.mkdir(parents=True, exist_ok=True)
    return folder

def delete_file(path:str):
    '''(str Path FileName)->int Status_code'''
    file = STORAGE_DIR / path
    if file.is_file():
        file.unlink()
        return 0
    else:
        return -1

def delete_folder(folder:str):
    '''(str FolderName)->int status_code'''
    fldr = STORAGE_DIR / folder
    if fldr.is_dir():
        shutil.rmtree(fldr)
    else:
        return -1


#REMOVE BEFORE DEPLOYMENT
if __name__ =="__main__":
    print(get_file_info("."))