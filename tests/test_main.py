from contextlib import closing
import cv2

from src.img_adquisition import capturar_fotogramas
from src.grid_alignment import align_grid, GridAlignmentError
from src.obtencion_matriz import obtener_matriz_puzzle
from src.marupeke_solver import solve
from src.solution_visualization import render_solucion, overlay_solution


def main():
    window_name = "Marupeke AR Solver (Pulsa Q o ESC para salir)"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    # Caché para no recalcular el solver si el tablero no ha cambiado
    last_board = None
    last_overlay_img = None

    print("Iniciando cámara... Pulsa 'q' o 'ESC' para salir.")

    try:
        with closing(capturar_fotogramas(indice=0)) as fotogramas:
            for frame in fotogramas:
                display_frame = frame.copy()

                try:
                    # 1. Detección y rectificación del grid
                    straight_binary, cells, T = align_grid(frame)

                    # 2. Clasificación de celdas
                    board = obtener_matriz_puzzle(straight_binary, cells)

                    # 3. Resolución (solo si el tablero detectado cambia respecto al frame anterior)
                    if board != last_board:
                        tiene_solucion, _, sol_solo_rellenadas = solve(board)

                        if tiene_solucion and sol_solo_rellenadas is not None:
                            last_board = board
                            # Pasamos el grid detectado para mayor precisión al superponer
                            last_overlay_img = render_solucion(sol_solo_rellenadas)
                        else:
                            # Si en este frame hubo ruido al clasificar y no tiene solución,
                            # invalidamos caché para reintentar en el siguiente frame
                            last_board = None
                            last_overlay_img = None

                    # 4. Superposición en tiempo real (Realidad Aumentada)
                    if last_overlay_img is not None:
                        display_frame = overlay_solution(
                            overlay_img=last_overlay_img,
                            background_img=frame,
                            T=T,
                            k=0.6
                        )

                except GridAlignmentError:
                    # No hay tablero válido en este frame (desenfocado, cortado o fuera de cámara).
                    # Simplemente mostramos el vídeo en directo sin interrumpir la ejecución.
                    pass

                cv2.imshow(window_name, display_frame)

                # Control de salida
                key = cv2.waitKey(1) & 0xFF
                if key in (ord("q"), ord("Q"), 27):  # 'q' o ESC
                    break
                if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
                    break

    except RuntimeError as e:
        print(f"Error de cámara: {e}")
    finally:
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()