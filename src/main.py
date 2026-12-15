from src.solution_visualization import overlay_solution
from src.vision_solver import solve_visual_marupeke
from src.obtencion_matriz import obtener_matriz_puzzle
from src.grid_alignment import align_grid
from src.marupeke_solver import solve
from src.img_preprocessing import preprocesar_imagen
import cv2

# Video setup - capture and display

# Loop for refresh working image
# Capture one image
or_img = 0 # video_capture() # TODO

# binary es la captura de la imagen del marupeke !!!!
preprocessed = preprocesar_imagen(or_img, ["Imagen binaria", "Binaria Otsu"])

binary = cv2.bitwise_and(preprocessed["Imagen binaria"], preprocessed["Binaria Otsu"])


''' straight_binary --> es la imagen binarizada y con perspectiva buena
    cells --> es la matriz cells[i][j] = (x, y, width, height)
    matrix --> es lo de la perspectiva par angela '''
straight_binary, cells, matrix = align_grid(binary)

# Detect puzzle
sol_matrix = obtener_matriz_puzzle(straight_binary, cells)

print("Detected matrix:")
for fila in sol_matrix:
    print(" ".join(fila))
    
# Solve puzzle
tiene_solucion, solution = solve(sol_matrix)

if tiene_solucion:
    # Try until find puzzle
    sol_img = solve_visual_marupeke(or_img)

    # When found solution, display overlaying with original image
    overlay_solution(or_img, sol_img)
else:
    print("El puzle detectado no tiene solución")
        
# Try until find puzzle
sol_img = solve_visual_marupeke(or_img)

# When found solution, display overlaying with original image 
overlay_solution(or_img, sol_img)

# Update display
# TODO