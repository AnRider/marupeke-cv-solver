from pathlib import Path
from datetime import datetime
import cv2
import numpy as np
import json

ROOT   = Path(__file__).resolve().parents[2]
DATA   = ROOT / "data"
RESULT = ROOT / "results"
SRC    = ROOT / "src"
TEST   = ROOT / "test"

ext = "png"

def save_result_image(folder_name: str, ref_name: str, img):
    """
    
    """
    folder_dir = RESULT / folder_name
    folder_dir.mkdir(parents=True, exist_ok=True)          # Creates folder if it didn't exits

    date = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
    file_dir = folder_dir / f"{ref_name}_{date}.{ext}"

    if not cv2.imwrite(str(file_dir), img):
        raise IOError(f"no se pudo guardar {file_dir}")
    
    return file_dir

def _to_json(obj):
    """Convert numpy types and other objects so json can save them."""
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, np.generic):          # np.int8, np.float32...
        return obj.item()
    if isinstance(obj, Exception):
        return f"{type(obj).__name__}: {obj}"
    return str(obj)                          # Path, enums, etc.


def save_result_data(folder_name: str, ref_name: str, data: dict):
    """Save data as a JSON file in RESULT/folder_name and return its path."""
    folder_dir = RESULT / folder_name
    folder_dir.mkdir(parents=True, exist_ok=True)

    date = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
    file_dir = folder_dir / f"{ref_name}_{date}.json"

    with open(file_dir, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=_to_json)

    return file_dir