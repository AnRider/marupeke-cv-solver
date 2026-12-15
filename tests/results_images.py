# Runs align_grid on the photos in PHOTOS and saves in results/grid_detection:
#   {photo}_straight.png -> the straightened binary image passed to cell_classification
#   {photo}_result.txt   -> the perspective matrix and the cells
# If a photo fails, saves what each step found before the error in failures/
# Run it from the project root: python tests\results_grid_alignment.py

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

PHOTOS = [
    "maru10x10_02_abajo.jpg",
    "maru10x10_02_derecha.jpg",
    "maru10x10_05_derecha.jpg",
    "maru9x9_01_abajo.jpg",
    "maru9x9_03_derecha.jpg",
]


def save_result(path, cells, matrix):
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

    (OUTPUT / f"{path.stem}_result.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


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


FAILURES.mkdir(parents=True, exist_ok=True)

for name in PHOTOS:
    path = next(IMAGES.rglob(name))
    photo = cargar_imagen(path)

    try:
        straight_binary, cells, matrix = align_grid(photo)
    except GridAlignmentError as error:
        print(f"{name} -> {type(error).__name__}: {error}")
        save_failure(path, error)
        continue

    cv2.imwrite(str(OUTPUT / f"{path.stem}_straight.png"), straight_binary)
    save_result(path, cells, matrix)
    print(f"{name} -> {len(cells)}x{len(cells[0])}") 