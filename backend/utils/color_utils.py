import numpy as np


def bgr_to_hex(bgr: np.ndarray) -> str:
    """Convert BGR color to hex string."""
    b, g, r = int(bgr[0]), int(bgr[1]), int(bgr[2])
    return f"#{r:02x}{g:02x}{b:02x}"


def bgr_to_rgb_tuple(bgr: np.ndarray) -> tuple:
    """Convert BGR color to RGB tuple."""
    return (int(bgr[2]), int(bgr[1]), int(bgr[0]))


def text_color_for_background(bgr: np.ndarray) -> tuple:
    """
    Determine appropriate text color (black or white) based on background luminance.

    Args:
        bgr: Background color in BGR format

    Returns:
        BGR tuple for text color (black or white)
    """
    # Convert to RGB and calculate relative luminance
    r, g, b = int(bgr[2]), int(bgr[1]), int(bgr[0])

    # Luminance formula (ITU-R BT.709)
    luminance = 0.2126 * r + 0.7152 * g + 0.0722 * b

    # Return black for light backgrounds, white for dark
    if luminance > 128:
        return (0, 0, 0)  # Black
    else:
        return (255, 255, 255)  # White
