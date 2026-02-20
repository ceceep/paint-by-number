import numpy as np
import cv2


def validate_and_load_image(file_bytes: bytes, max_dimension: int = 1200) -> np.ndarray:
    """
    Validate and load an image from bytes.

    Args:
        file_bytes: Raw image file bytes
        max_dimension: Maximum dimension for resizing

    Returns:
        BGR uint8 numpy array

    Raises:
        ValueError: If image is invalid or doesn't meet requirements
    """
    # Check file size (max 20MB)
    max_size = 20 * 1024 * 1024
    if len(file_bytes) > max_size:
        raise ValueError(f"File size exceeds maximum of 20MB")

    # Decode image
    nparr = np.frombuffer(file_bytes, np.uint8)
    img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

    if img is None:
        raise ValueError("Failed to decode image. Please upload a valid image file.")

    h, w = img.shape[:2]

    # Validate dimensions
    if h < 100 or w < 100:
        raise ValueError(f"Image too small ({w}x{h}). Minimum size is 100x100 pixels.")

    if h > 10000 or w > 10000:
        raise ValueError(f"Image too large ({w}x{h}). Maximum size is 10000x10000 pixels.")

    # Resize if necessary
    if max(h, w) > max_dimension:
        scale = max_dimension / max(h, w)
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA)

    return img
