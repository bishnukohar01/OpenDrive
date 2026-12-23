from pathlib import Path
import re

STORAGE_DIR = Path("./storage")

RESERVED = {"CON", "PRN", "AUX", "NUL",
            *(f"COM{i}" for i in range(1, 10)),
            *(f"LPT{i}" for i in range(1, 10))}



def count_files(path:str, reccur=0):
    folder = Path(path)

    if not folder.is_dir():
        return -1
    if reccur == 0:
        return sum(1 for f in folder.iterdir() if f.is_file())
    if reccur == 1:
        return sum(1 for f in folder.rglob("*") if f.is_file())

def get_file_names_recursive(path):
    folder = Path(path)

    if not folder.is_dir():
        return -1

    items = [str(f) for f in folder.rglob("*") if f.is_file()]
    
    return {i: value for i, value in enumerate(items, start=1)}


def is_valid_folder_name(name:str):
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
    parts = path.split("/")
    if not all(is_valid_folder_name(part) for part in parts):
        return 1
    folder = STORAGE_DIR.joinpath(*parts)
    folder.mkdir(parents=True, exist_ok=True)
    return folder
