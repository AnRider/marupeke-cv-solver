import cv2
import numpy as np

from src.img_preprocessing import preprocesar_imagen


class GridAlignmentError(Exception):
    """Base error of this module."""

class GridNotFoundError(GridAlignmentError):
    """No grid border found in the image."""

class GridCutOffError(GridAlignmentError):
    """The grid touches the image edge, so it is not fully visible."""

class PerspectiveError(GridAlignmentError):
    """The grid corners cannot be used to straighten the image."""

class LineDetectionError(GridAlignmentError):
    """The grid lines could not be found or are not evenly spaced."""

class GridSizeError(GridAlignmentError):
    """The number of cells does not make sense."""


def grid_border(binary, min_area=0.05, margin=5, min_holes=4):
    """Return the 4 grid corners: top-left, top-right, bottom-right, bottom-left."""

    height, width = binary.shape
    image_area = height * width

    inversed = ~binary
    contours, hierarchy = cv2.findContours(inversed, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    if hierarchy is None:
        raise GridNotFoundError("The image has no contours")
    parents = hierarchy[0][:, 3]  # contour that contains each contour

    candidates = []
    for i, contour in enumerate(contours):
        area = cv2.contourArea(contour)
        if area < min_area * image_area:
            continue

        # the cells of the grid areholes; the paper edge has only one. holes smaller than area / 2500 are noise
        holes = 0
        for j in np.where(parents == i)[0]:
            if cv2.contourArea(contours[j]) > area / 2500:
                holes += 1
        if holes < min_holes:
            continue

        hull = cv2.convexHull(contour)
        perimeter = cv2.arcLength(hull, True)
        approx = cv2.approxPolyDP(hull, 0.02 * perimeter, True)

        if len(approx) == 4 and cv2.isContourConvex(approx):
            candidates.append((hull, approx))

    if len(candidates) == 0:
        raise GridNotFoundError(
            f"No 4-corner shape with at least {min_holes} cells "
            f"covering at least {min_area:.0%} of the image"
        )

    hull, approx = max(candidates, key=lambda candidate: cv2.contourArea(candidate[0]))
    points = hull.reshape(-1, 2).astype(np.float32)

    # approx can cut a corner. Move each corner to the hull point furthest
    # from the line between its two neighbours (on its own side)
    corners = approx.reshape(4, 2).astype(np.float32)
    for _ in range(2):
        for i in range(4):
            before, after = corners[i - 1], corners[(i + 1) % 4]
            dx, dy = after - before
            distances = dx * (points[:, 1] - before[1]) - dy * (points[:, 0] - before[0])
            side = dx * (corners[i][1] - before[1]) - dy * (corners[i][0] - before[0])
            corners[i] = points[np.argmax(distances * np.sign(side))]

    center = corners.mean(axis=0)

    # Order clockwise, starting with the corner closest to the top-left
    angles = np.arctan2(corners[:, 1] - center[1], corners[:, 0] - center[0])
    corners = corners[np.argsort(angles)]
    corners = np.roll(corners, -np.argmin(corners.sum(axis=1)), axis=0)

    for x, y in corners:
        if x < margin or y < margin or x > width - margin or y > height - margin:
            raise GridCutOffError(
                f"Corner ({x:.0f}, {y:.0f}) is less than {margin} px from the image edge"
            )

    return corners



def correct_perspective(original, corners, side=900, min_side=50):
    """transform the grid into a side x side image"""

    for i in range(4):
        length = np.linalg.norm(corners[i] - corners[(i + 1) % 4])
        if length < min_side:
            raise PerspectiveError(f"Grid side of {length:.0f} px, minimum is {min_side} px")

    target = np.array([[0, 0], [side, 0], [side, side], [0, side]], dtype=np.float32)
    matrix = cv2.getPerspectiveTransform(corners, target)
    straight_original = cv2.warpPerspective(original, matrix, (side, side))

    # Otsu keeps black cells filled, adaptive keeps the grey symbols
    straight = preprocesar_imagen(straight_original)
    straight_binary = cv2.bitwise_and(straight["Imagen binaria"], straight["Binaria Otsu"])

    straight_binary = remove_specks(straight_binary)

    return straight_binary, matrix

def remove_specks(binary, min_size=80):
    """Remove dots smaller than min_size pixels (noise)."""

    _, labels, stats, _ = cv2.connectedComponentsWithStats(~binary, connectivity=8)
    small = np.where(stats[:, cv2.CC_STAT_AREA] < min_size)[0]
    small = small[small != 0]  # label 0 is the background, not a blob

    clean = binary.copy()
    clean[np.isin(labels, small)] = 255
    return clean

def grid_lines(straight_binary, min_ink=0.5):
    """Return the positions of the horizontal and vertical grid lines."""

    ink = straight_binary == 0

    row_lines = find_lines(ink.mean(axis=1), min_ink)
    column_lines = find_lines(ink.mean(axis=0), min_ink)

    if row_lines is None:
        raise LineDetectionError(f"No evenly spaced lines with at least {min_ink:.0%} ink in rows")
    if column_lines is None:
        raise LineDetectionError(f"No evenly spaced lines with at least {min_ink:.0%} ink in columns")

    return row_lines, column_lines


def find_lines(profile, min_ink, min_cell=10):
    """Return the line positions in one direction, or None.
    Keeps the biggest number of cells n where there is ink at every
    expected line position k * side / n."""

    side = len(profile)
    best = None

    for n in range(2, side // min_cell + 1):
        cell = side / n
        window = int(cell / 5)

        lines = [0]  # outer lines are the image edges

        for k in range(1, n):
            expected = int(round(k * cell))
            start = max(0, expected - window)
            end = min(side, expected + window + 1)
            part = profile[start:end]

            if part.max() < min_ink:
                break

            darkest = np.where(part == part.max())[0]
            lines.append(start + int(darkest.mean()))

        if len(lines) == n:
            lines.append(side)
            best = lines

    return best



def check_grid_size(row_lines, column_lines):
    """Return (rows, columns) if rows and columns match."""

    rows = len(row_lines) - 1
    columns = len(column_lines) - 1

    if rows != columns:
        raise GridSizeError(f"Detected {rows}x{columns}, rows and columns differ")

    return rows, columns



def build_cells(row_lines, column_lines):
    """Return cells[i][j] = (x, y, width, height)."""

    cells = []
    for i in range(len(row_lines) - 1):
        row = []
        for j in range(len(column_lines) - 1):
            x = column_lines[j]
            y = row_lines[i]
            width = column_lines[j + 1] - x
            height = row_lines[i + 1] - y
            row.append((x, y, width, height))
        cells.append(row)

    return cells



def align_grid(original):
    """Return the straightened binary grid, its cells and the perspective matrix."""

    preprocessed = preprocesar_imagen(original)
    corners = grid_border(preprocessed["Imagen binaria"])
    straight_binary, matrix = correct_perspective(original, corners)
    row_lines, column_lines = grid_lines(straight_binary)
    if check_grid_size(row_lines, column_lines):
        cells = build_cells(row_lines, column_lines)
    else:
        raise GridSizeError("Inconsistent grid size")

    return straight_binary, cells, matrix