# Imports
import cv2
import numpy as np
from time import perf_counter_ns
import warnings

# internal
from src.img_preprocessing import cargar_imagen
from src.aux_tools.file_utils import DATA, save_result_image
from src.grid_alignment import build_cells

X = "X"
O = "0"
EMPTY = "?"
BLOCKED = "#"
ORIGINAL = "." # celda originalmente ocupada por x o 0

SIZE = 900   # lado del cuadrado rectificado (y de la imagen solución)
MARGIN = 2

def create_fixed_grid(n: int, side : int = SIZE , margin:int = MARGIN):
    lines = [margin + round(k * side / n) for k in range(n + 1)]

    row_lines = list(lines)
    column_lines = list(lines)
    cells = build_cells(row_lines, column_lines)

    return row_lines, column_lines, cells

def create_empty_img(size = SIZE):
    return np.full((size, size, 3), 255, dtype=np.uint8)

def draw_grid(img, row_lines, column_lines, color=(0, 0, 0), thickness=2):
    """Return a copy of img with the grid lines drawn on it."""
    h, w = img.shape[:2]

    x_start, x_end = column_lines[0], min(column_lines[-1], w - 1)
    y_start, y_end = row_lines[0], min(row_lines[-1], h - 1)

    for y in row_lines:
        y = min(y, h - 1)
        cv2.line(img, (x_start, y), (x_end, y), color, thickness)

    for x in column_lines:
        x = min(x, w - 1)
        cv2.line(img, (x, y_start), (x, y_end), color, thickness)

    return img

def draw_symbols(img, solution, cells, color=(0, 0, 0), thickness=2, draw_black = True):
    """Draw X, O and blocked cells of solution on img (in place).

    cells: cells[i][j] = (x, y, w, h)
    solucion: solution matrix with str symbols
    draw_black: flag for fill black cells in output image
    """
    n = len(solution) 

    empty = []

    for i in range(n):
        for j in range(n):
            value = solution[i][j]

            if value in (EMPTY, ORIGINAL):     # las celdas originales se saltan
                if value == EMPTY:             # if any empty cell there is a warning
                    empty.append((i, j))
                continue

            x, y, w, h = cells[i][j]
            side = min(w, h)
            pad = int(side * 0.2)

            if value == X:
                cv2.line(img, (x + pad, y + pad), (x + w - pad, y + h - pad),
                         color, thickness, cv2.LINE_AA)
                cv2.line(img, (x + w - pad, y + pad), (x + pad, y + h - pad),
                         color, thickness, cv2.LINE_AA)

            elif value == O:
                center = (x + w // 2, y + h // 2)
                radius = side // 2 - pad
                cv2.circle(img, center, radius, color, thickness, cv2.LINE_AA)

            elif value == BLOCKED:
                if draw_black:
                    cv2.rectangle(img, (x, y), (x + w, y + h), color, cv2.FILLED)

    if empty:
        warnings.warn(f"Solution has {len(empty)} empty cell(s): {empty}")

def render_solucion(solution, size=SIZE, margin=MARGIN, grid_detected=None):
    """Return a white square BGR image (size×size) with the solved board.
    
    grid_detected: (row_lines, column_lines, cells) from the detected grid,
                   or None to generate a regular grid.
    """
    n = len(solution) 
    l = size - 2 * margin
    img = create_empty_img(size)

    if grid_detected is not None:
        row_lines, column_lines, cells = grid_detected
    else:
        row_lines, column_lines, cells = create_fixed_grid(n, l,  margin)

    print("img:", img.shape, "n:", n, "side:", l)
    print("lines:", row_lines)
    print("cell 0,0:", cells[0][0])

    draw_grid(img, row_lines, column_lines, thickness=3)
    draw_symbols(img, solution, cells, draw_black = True)

    return img


def undo_persective(img, corners , size = SIZE):
    # Wish form is a square of solution of fixed size
    square = np.float32([[0, 0], [size, 0], [size, size], [0, size]])

    # Define transform
    T = cv2.getPerspectiveTransform(corners, square)

    # Apply transform and return
    img_fixed = cv2.warpPerspective(img, T, (size, size), flags = cv2.INTER_CUBIC)

    return img_fixed, T

def overlay_solution(overlay_img, background_img, T,
                     k=0.6,     # Opacity factor
                     show_process = False):

    h_bg, w_bg = background_img.shape[:2]

    # Apply perspective
    overlay_pers = cv2.warpPerspective(overlay_img, T, (w_bg, h_bg),
                                    flags=cv2.WARP_INVERSE_MAP, # Reverse transform
                                    borderMode=cv2.BORDER_CONSTANT,     # White background 
                                    borderValue=(255,255,255))

    # Change opacity for overlay
    transl_img = cv2.convertScaleAbs(overlay_pers, alpha=k, beta=(1 - k) * 255)

    print(f"Background size {background_img.shape} \n",
          f"overlay size {transl_img.shape}")

    # Multiply for overlaying       
    #transl_bgr = cv2.cvtColor(transl_img, cv2.COLOR_GRAY2BGR)   # Tranform to color to match original image
    overlayed_img = cv2.multiply(background_img, transl_img, scale=1/255)

    if show_process:
        for nombre, im in [("1 overlay_pers", overlay_pers),
                   ("2 transl_img", transl_img),
                   ("3 resultado", overlayed_img)]:
            cv2.namedWindow(nombre, cv2.WINDOW_NORMAL)
            cv2.imshow(nombre, im)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


    return overlayed_img


if __name__=="__main__":
    dir = DATA / "datasets" / "maru6x6_01_abajo.png" 
    I = cargar_imagen(dir)

    # Preprocesado
    I = cv2.resize(I,[256,256])

    t_start = perf_counter_ns()

    I_t, T = undo_persective(I)

    t_process = (perf_counter_ns() - t_start)
    print(f"Perspective correction done in {t_process} ns")

    print(f"Transform = {T}")

    dir_sol = DATA / "sol_example" / "maru6x6_01_sol_ejemplo.png"
    I_sol = cargar_imagen(dir_sol)
    I_sol = cv2.resize(I_sol,[256,256])

    t_start = perf_counter_ns()

    I_final = overlay_solution(overlay_img=I_sol, background_img= I, T=T,
                               k=0.6, show_process=True)

    t_process = (perf_counter_ns() - t_start)
    print(f"Solution overlaying done in {t_process} ns")

    save_result_image("Perspective", "undo_persp_v2_maru6x6_01_abajo",I_t)
    save_result_image("Perspective", "apply_overlay_v2_maru6x6_01_abajo",I_final)

    # Show results:
    cv2.namedWindow("Original image", cv2.WINDOW_NORMAL)
    cv2.imshow("Original image", I)

    cv2.namedWindow("Perspective_correction_test", cv2.WINDOW_NORMAL)
    cv2.imshow("Perspective correction", I_t)
    

    cv2.namedWindow("Apply_perspective_test", cv2.WINDOW_NORMAL)
    cv2.imshow("Apply perspective", I_final)

    cv2.waitKey(0)
    cv2.destroyAllWindows()





