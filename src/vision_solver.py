import cv2
from time import perf_counter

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
    status, M_sol, M_sol_no_init = solve(M_prob)

    # Create solution image to return
    img_sol = render_solucion(M_sol)

    # overlay
    img_final = overlay_solution(img_sol, img_or, T)

    return img_final

def solve_visual_marupeke_test(img_or):
    """ Main vision block. From the original picture returns normalize solution image.
        Combines all functions. """

    times = {}

    # Grid detection
    t0 = perf_counter()
    straight_umbral_img, cells, T = align_grid(img_or)
    times["grid"] = perf_counter() - t0

    # Cell classification
    t0 = perf_counter()
    M_prob = obtener_matriz_puzzle(straight_umbral_img, cells)
    times["cell_class"] = perf_counter() - t0

    # Teorical solution
    t0 = perf_counter()
    status, M_sol, M_sol_no_init = solve(M_prob)
    times["puz_sol"] = perf_counter() - t0
    img_prob = render_solucion(M_prob)

    # Create solution image to return
    t0 = perf_counter()
    if status:      # Solo si hay solucion
        img_sol = render_solucion(M_sol)
        img_overlay = render_solucion(M_sol_no_init)

        # overlay
        img_final = overlay_solution(img_overlay, img_or, T)
    else:
        img_sol = None
        img_final = None
    times["sol_overlay"] = perf_counter() - t0

    times["total"] = sum(times.values())

    data = {
    "status": str(status),                 
    "error": None,      # TODO                     
    "n": None if M_prob is None else len(M_prob),
    "tablero_detectado": None if M_prob is None else ["".join(fila) for fila in M_prob],        
    "solucion": None if M_sol is None else ["".join(fila) for fila in M_sol],
    "times": times
    }

    return img_final, img_prob, img_sol, data
