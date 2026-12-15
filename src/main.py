from solution_visualization import overlay_solution
from vision_solver import solve_visual_marupeke
from obtencion_matriz import obtener_matriz_puzzle
from grid_alignment import align_grid

# Video setup - capture and display

# Loop for refresh working image
# Capture one image
or_img = 0 # video_capture() # TODO

# original es la captura de la imagen del marupeke

# straight_binary es la imagen binarizada y con perspectiva buena
# cells es la matriz cells[i][j] = (x, y, width, height)
# matrix es lo de la perspectiva par angela
(straight_binary, cells, matrix) = align_grid(original)

# Detect and solve puzzle
sol_matrix = obtener_matriz_puzzle(straight_binary, cells)

print("Detected matrix:")
for fila in sol_matrix:
    print(" ".join(fila))
    
# Try until find puzzle
sol_img = solve_visual_marupeke(or_img)

# When found solution, display overlaying with original image 
overlay_solution(or_img, sol_img)

# Update display
# TODO