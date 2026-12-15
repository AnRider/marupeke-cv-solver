import cv2

from src.img_preprocessing import preprocesar_imagen
from src.grid_alignment import grid_border, grid_lines, align_grid
from src.obtencion_matriz import obtener_matriz_puzzle
from src.marupeke_solver import MarupekeSolver, solve
from src.solution_visualization import overlay_solution, render_solucion

def solve_visual_marupeke(img_or):
    """ Main vision block. From the original picture returns normalize solution image.
        Combines all functions. """

    # Preprocessing
    pre_img = preprocesar_imagen(img_or, "Imagen binaria", "Binaria Otsu")
    umbral_img = cv2.bitwise_and(pre_img["Imagen binaria"], pre_img["Binaria Otsu"])


    # Grid detection
    straight_umbral_img, cells, T = align_grid(umbral_img)

    # Cell classification
    M_prob = obtener_matriz_puzzle(straight_umbral_img, cells)

    # Teorical solution
    M_sol = MarupekeSolver(M_prob)

    # Create solution image to return
    img_sol = render_solucion(M_sol)

    # overlay
    img_final = overlay_solution(img_sol, img_or, T)

    return img_final
