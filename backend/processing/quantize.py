import numpy as np
import cv2


def quantize_colors(img_bgr: np.ndarray, num_colors: int, max_iter: int) -> tuple:
    """
    Quantize image colors using k-means clustering in LAB color space.

    Args:
        img_bgr: Input image in BGR format
        num_colors: Number of colors in the palette
        max_iter: Maximum iterations for k-means

    Returns:
        Tuple of (palette_lab, palette_bgr, pixel_labels)
        - palette_lab: Color palette in LAB space (num_colors, 3)
        - palette_bgr: Color palette in BGR space (num_colors, 3)
        - pixel_labels: Label for each pixel as (h, w) int32 array
    """
    h, w = img_bgr.shape[:2]

    # Convert BGR to LAB for better perceptual clustering
    img_lab = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2LAB)

    # Reshape to list of pixels
    pixels_lab = img_lab.reshape(-1, 3).astype(np.float32)

    # K-means clustering criteria
    criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, max_iter, 1.0)

    # Run k-means with k-means++ initialization
    _, labels, centers_lab = cv2.kmeans(
        pixels_lab,
        num_colors,
        None,
        criteria,
        attempts=10,
        flags=cv2.KMEANS_PP_CENTERS
    )

    # Convert centers back to BGR
    centers_lab_uint8 = np.uint8(centers_lab)
    centers_lab_img = centers_lab_uint8.reshape(1, -1, 3)
    centers_bgr_img = cv2.cvtColor(centers_lab_img, cv2.COLOR_LAB2BGR)
    palette_bgr = centers_bgr_img.reshape(-1, 3)

    # Reshape labels to image dimensions
    pixel_labels = labels.reshape(h, w).astype(np.int32)

    return centers_lab, palette_bgr, pixel_labels
