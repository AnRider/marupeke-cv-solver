# 1. Picks a random photo of each size, runs align_grid and saves:
#      {size}_straight.png  -> the straightened binary image passed to cell_classification
#      {size}_result.txt    -> the perspective matrix and the cells
# 2. Runs every photo and, for the ones that fail, saves in failures/
#    what each step found before the error, plus errors.txt
# Run it from the project root: python tests\results_images.py

import random
import re
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).parents[1]
sys.path.insert(0, str(ROOT))

from src.img_preprocessing import cargar_imagen, preprocesar_imagen
from src.grid_alignment import (
    align_grid, grid_border, correct_perspective, find_lines, GridAlignmentError
)


IMAGES = ROOT / "data" / "imagenes"
OUTPUT = ROOT / "results" / "grid_detection"
FAILURES = OUTPUT / "failures"
RED = (0, 0, 255)


def camera_photos(folder):
    return [
        path for path in folder.rglob("*.jpg")
        if re.search(r"_(frontal|arriba|abajo|izquierda|derecha)\.jpg$", path.name)
    ]


def save_result(path, size, cells, matrix):
    lines = [
        f"Photo: {path.name}",
        f"Size: {len(cells)}x{len(cells[0])}",
        "",
        "Perspective matrix (photo -> straight image):",
        np.array2string(matrix, precision=4, suppress_small=True),
        "",
        "Cells: cells[i][j] = (x, y, width, height)",
    ]
    for i, row in enumerate(cells):
        lines.append(f"row {i}: " + "  ".join(str(cell) for cell in row))

    (OUTPUT / f"{size}_result.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def shrink(image):
    scale = 1000 / max(image.shape[:2])
    return cv2.resize(image, None, fx=scale, fy=scale)


def write_error(image, error):
    cv2.putText(image, type(error).__name__, (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.5, RED, 3)


def save_failure(path, error):
    """Run the steps one by one and save what each one found before the error."""
    photo = cargar_imagen(path)
    binary = preprocesar_imagen(photo, "Imagen binaria")["Imagen binaria"]
    name = path.stem
    thickness = max(2, photo.shape[1] // 400)

    try:
        corners = grid_border(binary)
    except GridAlignmentError:
        drawing = shrink(photo)
        write_error(drawing, error)
        cv2.imwrite(str(FAILURES / f"{name}_detected.jpg"), drawing)
        return

    # Step 1: the border that was found
    drawing = photo.copy()
    cv2.polylines(drawing, [corners.astype(np.int32)], True, RED, thickness)
    drawing = shrink(drawing)
    write_error(drawing, error)
    cv2.imwrite(str(FAILURES / f"{name}_detected.jpg"), drawing)

    try:
        straight_binary, matrix = correct_perspective(photo, corners)
    except GridAlignmentError:
        return

    # Step 3: the lines that were found (if any) in each direction
    ink = straight_binary == 0
    row_lines = find_lines(ink.mean(axis=1), 0.5)
    column_lines = find_lines(ink.mean(axis=0), 0.5)

    straight = cv2.cvtColor(straight_binary, cv2.COLOR_GRAY2BGR)
    side = straight.shape[0]
    for y in row_lines or []:
        cv2.line(straight, (0, y), (side, y), RED, 2)
    for x in column_lines or []:
        cv2.line(straight, (x, 0), (x, side), RED, 2)
    write_error(straight, error)
    cv2.imwrite(str(FAILURES / f"{name}_straight.png"), straight)


# One random photo of each size

folders = [f for f in IMAGES.iterdir() if re.fullmatch(r"\d+x\d+", f.name)]
for folder in sorted(folders, key=lambda f: int(f.name.split("x")[0])):
    photos = camera_photos(folder)
    if not photos:
        continue

    path = random.choice(photos)
    photo = cargar_imagen(path)

    try:
        straight_binary, cells, matrix = align_grid(photo)
    except GridAlignmentError as error:
        print(f"{folder.name}: {path.name} -> {type(error).__name__}: {error}")
        continue

    cv2.imwrite(str(OUTPUT / f"{folder.name}_straight.png"), straight_binary)
    save_result(path, folder.name, cells, matrix)
    print(f"{folder.name}: {path.name} -> {len(cells)}x{len(cells[0])}")


# Every photo, saving the ones that fail

FAILURES.mkdir(parents=True, exist_ok=True)
errors = []

for path in sorted(camera_photos(IMAGES)):
    try:
        align_grid(cargar_imagen(path))
    except GridAlignmentError as error:
        line = f"{path.name}: {type(error).__name__}: {error}"
        print(line)
        errors.append(line)
        save_failure(path, error)

(FAILURES / "errors.txt").write_text("\n".join(errors) + "\n", encoding="utf-8")
print(f"{len(errors)} failures saved in {FAILURES}")