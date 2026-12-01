from solution_visualization import overlay_solution
from vision_solver import solve_visual_marupeke

# Video setup - capture and display

# Loop for refresh working image
# Capture one image
or_img = 0 # video_capture() # TODO

# Detect and solve puzzle
# Try until find puzzle
sol_img = solve_visual_marupeke(or_img)

# When found solution, display overlaying with original image 
overlay_solution(or_img, sol_img)

# Update display
# TODO