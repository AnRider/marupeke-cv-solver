from solution_visualization import overlay_solution
from vision_solver import solve_visual_marupeke
from obtencion_matriz import obtener_matriz_puzzle

# Video setup - capture and display

# Loop for refresh working image
# Capture one image
or_img = 0 # video_capture() # TODO

# img_binaria viene del código de estel

# celdas viene del código de estel

# Detect and solve puzzle
sol_matrix = obtener_matriz_puzzle(img_binaria, celdas)

print("Detected matrix:")
for fila in sol_matrix:
    print(" ".join(fila))
    
# Try until find puzzle
sol_img = solve_visual_marupeke(or_img)

# When found solution, display overlaying with original image 
overlay_solution(or_img, sol_img)

# Update display
# TODO