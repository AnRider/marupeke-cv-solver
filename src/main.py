# Run it from the project root:
#   python -m src.main video.mp4     -> uses a video file
#   python -m src.main               -> uses the camera
# Press Q or Esc (or close the window) to quit.
 
import sys
from contextlib import closing
 
import cv2
 
from src.img_adquisition import capturar_fotogramas
from src.grid_alignment import GridAlignmentError, align_grid
from src.obtencion_matriz import obtener_matriz_puzzle
from src.marupeke_solver import solve
from src.solution_visualization import render_solucion, overlay_solution
 
 
WINDOW = "Marupeke solver (Q o ESC para salir)"

 
def main(source=0):
    cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
    
    last_board = None
    last_overlay_img = None

    try:
        with closing(capturar_fotogramas(source)) as frames:
            for frame in frames:
                try:
                    # Grid detection
                    straight_umbral_img, cells, T = align_grid(frame)
                
                    # Cell classification
                    board = obtener_matriz_puzzle(straight_umbral_img, cells)

                    # Solve the puzzle only once per board
                    if board != last_board:
                        last_board = board
                        status, _, M_sol_no_init = solve(board)
                        last_overlay_img = render_solucion(M_sol_no_init) if status else None
                    
                    # Create solution image to return
                    if last_overlay_img is not None:
                        solution_frame = overlay_solution(last_overlay_img, frame, T)
                    else:
                        solution_frame = None

                except (GridAlignmentError, ValueError):
                    solution_frame = None
 
                # Without a solution, show the frame as it is
                cv2.imshow(WINDOW, frame if solution_frame is None else solution_frame)
 
                key = cv2.waitKey(1) & 0xFF
                if key in (27, ord("q"), ord("Q")):
                    break
                if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
                    break
 
    except RuntimeError:
        # capturar_fotogramas raises it when the video ends (or the camera fails)
        print("Fin del vídeo")
    finally:
        cv2.destroyAllWindows()
 
 
if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else 0)