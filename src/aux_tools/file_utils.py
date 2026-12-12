from pathlib import Path
from datetime import datetime
import cv2
import numpy as np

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

