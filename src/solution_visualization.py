# Imports
import cv2
import numpy as np
from time import perf_counter_ns

# internal
from img_preprocessing import cargar_imagen
from aux_tools.file_utils import DATA, save_result_image

SIZE = 256   # lado del cuadrado rectificado (y de la imagen solución)

def undo_persective(img, size = SIZE):
    # Detect corners    TODO -> Estel aparte
    corners = np.float32([[56, 90],
                          [190, 90],
                          [234, 206],
                          [23, 205]
                          ])

    # Wish form is a square of solution of fixed size
    square = np.float32([[0, 0], [size, 0], [size, size], [0, size]])

    # Define transform
    T = cv2.getPerspectiveTransform(corners, square)

    # Apply transform and return
    img_fixed = cv2.warpPerspective(img, T, (size, size), flags = cv2.INTER_CUBIC)

    return img_fixed, T

def overlay_solution(overlay_img, background_img, T,
                     k=0.6,     # Opacity factor
                     show_process = False):

    h_bg, w_bg = background_img.shape[:2]

    # Apply perspective
    overlay_pers = cv2.warpPerspective(overlay_img, T, (w_bg, h_bg),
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

    t_start = perf_counter_ns()

    I_t, T = undo_persective(I)

    t_process = (perf_counter_ns() - t_start)
    print(f"Perspective correction done in {t_process} ns")

    print(f"Transform = {T}")

    dir_sol = DATA / "sol_example" / "maru6x6_01_sol_ejemplo.png"
    I_sol = cargar_imagen(dir_sol)
    I_sol = cv2.resize(I_sol,[256,256])

    t_start = perf_counter_ns()

    I_final = overlay_solution(overlay_img=I_sol, background_img= I, T=T,
                               k=0.6, show_process=True)

    t_process = (perf_counter_ns() - t_start)
    print(f"Solution overlaying done in {t_process} ns")

    save_result_image("Perspective", "undo_persp_v2_maru6x6_01_abajo",I_t)
    save_result_image("Perspective", "apply_overlay_v2_maru6x6_01_abajo",I_final)

    # Show results:
    cv2.namedWindow("Original image", cv2.WINDOW_NORMAL)
    cv2.imshow("Original image", I)

    cv2.namedWindow("Perspective_correction_test", cv2.WINDOW_NORMAL)
    cv2.imshow("Perspective correction", I_t)
    

    cv2.namedWindow("Apply_perspective_test", cv2.WINDOW_NORMAL)
    cv2.imshow("Apply perspective", I_final)

    cv2.waitKey(0)
    cv2.destroyAllWindows()





