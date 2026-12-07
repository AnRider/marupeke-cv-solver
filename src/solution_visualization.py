# Imports
import cv2
import numpy as np
from time import perf_counter_ns

# internal
from captura import cargar_imagen
from aux_tools.file_utils import DATA, save_result_image

def undo_persective(img):
    # Detect corners    TODO
    corners = np.float32([[56, 90],
                          [190, 90],
                          [234, 206],
                          [23, 205]
                          ])

    # Keep square form from longest side
    sides = np.linalg.norm(corners - np.roll(corners, -1, axis=0), axis=1)
    L = int(round(sides.max()))
    square = np.float32([[0, 0], [L, 0], [L, L], [0, L]])

    # Define transform
    T = cv2.getPerspectiveTransform(corners, square)

    # Apply transform and return
    img_fixed = cv2.warpPerspective(img, T, (L, L), flags = cv2.INTER_CUBIC)

    return img_fixed, T, L

def overlay_solution(overlay_img, background_img, T, M , N,
                     k=0.6,     # Opacity factor
                     show_process = False):

    # Apply perspective
    overlay_pers = cv2.warpPerspective(overlay_img, T, (M, N),
                                    flags=cv2.WARP_INVERSE_MAP, # Reverse transform
                                    borderMode=cv2.BORDER_CONSTANT,     # White background 
                                    borderValue=(255,255,255))

    # Change opacity for overlay
    transl_img = cv2.convertScaleAbs(overlay_pers, alpha=k, beta=(1 - k) * 255)

    print(f"Background size {background_img.shape} \n",
          f"overlay size {transl_img.shape}")

    # Multiply for overlaying       
    #transl_bgr = cv2.cvtColor(transl_img, cv2.COLOR_GRAY2BGR)   # Tranform to color to match original image
    overlayed_img = cv2.multiply(background_img, transl_img, scale=1/255)

    if show_process:
        for nombre, im in [("1 overlay_pers", overlay_pers),
                   ("2 transl_img", transl_img),
                   ("3 resultado", overlayed_img)]:
            cv2.namedWindow(nombre, cv2.WINDOW_NORMAL)
            cv2.imshow(nombre, im)
        cv2.waitKey(0)
        cv2.destroyAllWindows()


    return overlayed_img


if __name__=="__main__":
    dir = DATA / "datasets" / "maru6x6_01_abajo.png" 
    I = cargar_imagen(dir)

    # Preprocesado
    I = cv2.resize(I,[256,256])
    M, N = I.shape[:2]

    t_start = perf_counter_ns()

    I_t, T, L = undo_persective(I)

    t_process = (perf_counter_ns() - t_start)
    print(f"Perspective correction done in {t_process} ns")

    print(f"Side = {L},\n Transform = {T}")

    dir_sol = DATA / "sol_example" / "maru6x6_01_sol_ejemplo.png"
    I_sol = cargar_imagen(dir_sol)
    I_sol = cv2.resize(I_sol,[256,256])

    t_start = perf_counter_ns()

    I_final = overlay_solution(overlay_img=I_sol, background_img= I, T=T, M=M, N=N,
                               k=0.6, show_process=True)

    t_process = (perf_counter_ns() - t_start)
    print(f"Solution overlaying done in {t_process} ns")

    save_result_image("Perspective", "undo_persp_v1_maru6x6_01_abajo",I_t)
    save_result_image("Perspective", "apply_overlay_v1_maru6x6_01_abajo",I_final)

    # Show results:
    cv2.namedWindow("Original image", cv2.WINDOW_NORMAL)
    cv2.imshow("Original image", I)

    cv2.namedWindow("Perspective_correction_test", cv2.WINDOW_NORMAL)
    cv2.imshow("Perspective correction", I_t)
    

    cv2.namedWindow("Apply_perspective_test", cv2.WINDOW_NORMAL)
    cv2.imshow("Apply perspective", I_final)

    cv2.waitKey(0)
    cv2.destroyAllWindows()





