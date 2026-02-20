import numpy as np
import cv2


def generate_superpixels(img_bgr: np.ndarray, n_segments: int, compactness: float, sigma: float) -> np.ndarray:
    """
    Generate superpixel segmentation using SLIC algorithm.

    Args:
        img_bgr: Input image in BGR format
        n_segments: Approximate number of superpixels
        compactness: Balance between color and spatial proximity
        sigma: Gaussian smoothing parameter

    Returns:
        Superpixel label map as int32 array with labels starting at 0
    """
    try:
        from skimage.segmentation import slic

        # Convert BGR to RGB and normalize to float
        img_rgb = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2RGB)
        img_float = img_rgb.astype(np.float64) / 255.0

        # Run SLIC
        segments = slic(
            img_float,
            n_segments=n_segments,
            compactness=compactness,
            sigma=sigma,
            start_label=0,
            channel_axis=2
        )

        return segments.astype(np.int32)

    except ImportError:
        # Fallback to watershed-based segmentation
        return _watershed_fallback(img_bgr, n_segments)


def _watershed_fallback(img_bgr: np.ndarray, n_segments: int) -> np.ndarray:
    """Fallback watershed-based segmentation if scikit-image is unavailable."""
    h, w = img_bgr.shape[:2]

    # Calculate grid size for approximate number of segments
    segment_size = int(np.sqrt(h * w / n_segments))
    segment_size = max(segment_size, 10)

    # Create grid-based markers
    markers = np.zeros((h, w), dtype=np.int32)
    marker_id = 1

    for y in range(0, h, segment_size):
        for x in range(0, w, segment_size):
            markers[y, x] = marker_id
            marker_id += 1

    # Apply watershed
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
    gradient = cv2.morphologyEx(gray, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))

    segments = cv2.watershed(img_bgr, markers)

    # Convert watershed output (-1 boundaries become 0)
    segments[segments == -1] = 0
    segments = segments - 1  # Shift to start at 0
    segments[segments < 0] = 0

    return segments.astype(np.int32)
