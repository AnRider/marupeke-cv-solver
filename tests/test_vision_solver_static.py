import cv2
import numpy as np
from time import perf_counter_ns

# internal
from src.img_preprocessing import cargar_imagen
from src.aux_tools.file_utils import DATA, save_result_image
from src.vision_solver import solve_visual_marupeke

if __name__=="__main__":
    name = "maru6x6_01_abajo.png" 
    dir = DATA / "datasets" / name 
    I = cargar_imagen(dir)

    I = cv2.resize(I,[1000,1000])


    I_final = solve_visual_marupeke(I)

    cv2.imshow("Original", I)
    cv2.imshow("Solucion", I_final)


    save_result_image('solve_static',f'sol_static_{name}',I_final)

    cv2.waitKey(0)
    cv2.destroyAllWindows()