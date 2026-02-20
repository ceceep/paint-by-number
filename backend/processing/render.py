import numpy as np
import cv2


def render_coloring_page(
    boundary_mask: np.ndarray,
    region_meta: dict,
    config,
    orig_h: int,
    orig_w: int
) -> np.ndarray:
    """
    Render the coloring page with boundaries and number labels.

    Args:
        boundary_mask: Binary boundary mask
        region_meta: Region metadata dict
        config: Pipeline configuration
        orig_h, orig_w: Original image dimensions

    Returns:
        Rendered coloring page as BGR uint8 array
    """
    scale = config.render_scale

    # Scale boundary mask
    h, w = boundary_mask.shape
    new_h, new_w = h * scale, w * scale
    scaled_boundary = cv2.resize(boundary_mask, (new_w, new_h), interpolation=cv2.INTER_NEAREST)

    # Create white canvas
    canvas = np.ones((new_h, new_w, 3), dtype=np.uint8) * 255

    # Draw black boundaries
    canvas[scaled_boundary > 0] = [0, 0, 0]

    # Draw number labels
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_thickness = 1

    for region_id, meta in region_meta.items():
        cx, cy = meta['centroid']
        color_idx = meta['color_idx']
        area = meta['area']

        # Scale centroid
        cx_scaled = cx * scale
        cy_scaled = cy * scale

        # Adaptive font size based on region area
        area_scaled = area * scale * scale
        font_scale = config.font_scale_base * np.sqrt(area_scaled / 500)
        font_scale = max(0.25, min(font_scale, 1.2))

        # Number to display (1-indexed)
        label = str(color_idx + 1)

        # Get text size
        (text_w, text_h), baseline = cv2.getTextSize(label, font, font_scale, font_thickness)

        # Center text on centroid
        text_x = int(cx_scaled - text_w / 2)
        text_y = int(cy_scaled + text_h / 2)

        # Draw text
        cv2.putText(
            canvas,
            label,
            (text_x, text_y),
            font,
            font_scale,
            (0, 0, 0),
            font_thickness,
            cv2.LINE_AA
        )

    return canvas


def render_preview(coloring_page: np.ndarray, max_dim: int = 800) -> np.ndarray:
    """
    Render a downsampled preview for web display.

    Args:
        coloring_page: Full resolution coloring page
        max_dim: Maximum dimension for preview

    Returns:
        Downsampled preview image
    """
    h, w = coloring_page.shape[:2]

    if max(h, w) <= max_dim:
        return coloring_page.copy()

    scale = max_dim / max(h, w)
    new_w = int(w * scale)
    new_h = int(h * scale)

    preview = cv2.resize(coloring_page, (new_w, new_h), interpolation=cv2.INTER_AREA)

    return preview
