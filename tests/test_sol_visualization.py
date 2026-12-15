import numpy as np
import cv2

from src.solution_visualization import render_solucion


if __name__=="__main__":
    solution_ej = np.array([
        ["X", "0", "X", "#"],
        ["0", "0", "X", "X"],
        ["#", "X", "0", "0"],
        ["X", "0", "#", "X"],
    ])


    img_fija = render_solucion(solution_ej)
    cv2.imshow("Fija", img_fija)

    cv2.waitKey(0)
    cv2.destroyAllWindows()



