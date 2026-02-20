import io
import os
import tempfile
import numpy as np
import cv2

from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.pdfgen import canvas as pdf_canvas
from reportlab.lib.colors import Color

from ..utils.color_utils import bgr_to_hex, bgr_to_rgb_tuple, text_color_for_background


def generate_pdf(
    coloring_page: np.ndarray,
    palette_bgr: np.ndarray,
    output_path: str,
    config
) -> None:
    """
    Generate PDF with coloring page and color legend.

    Args:
        coloring_page: Rendered coloring page image
        palette_bgr: Color palette in BGR format
        output_path: Path to save PDF
        config: Pipeline configuration
    """
    page_width, page_height = letter
    margin = config.margin_inches * inch

    # Create PDF
    c = pdf_canvas.Canvas(output_path, pagesize=letter)

    # Page 1: Coloring page image
    _draw_coloring_page(c, coloring_page, page_width, page_height, margin)

    c.showPage()

    # Page 2: Color legend
    _draw_color_legend(c, palette_bgr, page_width, page_height, margin, config)

    c.save()


def _draw_coloring_page(c, coloring_page, page_width, page_height, margin):
    """Draw the coloring page image fitted and centered on the page."""
    # Save image to temp file
    temp_dir = tempfile.gettempdir()
    temp_path = os.path.join(temp_dir, 'coloring_page_temp.png')
    cv2.imwrite(temp_path, coloring_page)

    # Calculate available space
    available_width = page_width - 2 * margin
    available_height = page_height - 2 * margin

    # Get image dimensions
    img_h, img_w = coloring_page.shape[:2]

    # Calculate scale to fit
    scale_w = available_width / img_w
    scale_h = available_height / img_h
    scale = min(scale_w, scale_h)

    # Calculate final dimensions
    final_w = img_w * scale
    final_h = img_h * scale

    # Center on page
    x = (page_width - final_w) / 2
    y = (page_height - final_h) / 2

    # Draw image
    c.drawImage(temp_path, x, y, width=final_w, height=final_h)

    # Clean up temp file
    try:
        os.remove(temp_path)
    except:
        pass


def _draw_color_legend(c, palette_bgr, page_width, page_height, margin, config):
    """Draw the color legend grid."""
    num_colors = len(palette_bgr)
    columns = config.legend_columns

    # Title
    c.setFont("Helvetica-Bold", 24)
    title_y = page_height - margin - 30
    c.drawCentredString(page_width / 2, title_y, "Color Legend")

    # Calculate grid layout
    available_width = page_width - 2 * margin
    available_height = page_height - margin - 80 - margin

    rows = (num_colors + columns - 1) // columns

    swatch_size = 28  # points
    cell_width = available_width / columns
    cell_height = min(50, available_height / rows)

    start_y = title_y - 50
    start_x = margin

    c.setFont("Helvetica-Bold", 10)

    for i, bgr in enumerate(palette_bgr):
        row = i // columns
        col = i % columns

        x = start_x + col * cell_width
        y = start_y - row * cell_height

        # Draw color swatch
        r, g, b = bgr_to_rgb_tuple(bgr)
        color = Color(r / 255.0, g / 255.0, b / 255.0)
        c.setFillColor(color)
        c.setStrokeColorRGB(0, 0, 0)
        c.rect(x, y - swatch_size, swatch_size, swatch_size, fill=1, stroke=1)

        # Draw number inside swatch
        text_color = text_color_for_background(bgr)
        c.setFillColorRGB(text_color[2] / 255.0, text_color[1] / 255.0, text_color[0] / 255.0)
        c.setFont("Helvetica-Bold", 12)

        num_str = str(i + 1)
        text_width = c.stringWidth(num_str, "Helvetica-Bold", 12)
        c.drawString(x + (swatch_size - text_width) / 2, y - swatch_size + 10, num_str)

        # Draw hex code
        c.setFillColorRGB(0, 0, 0)
        c.setFont("Helvetica", 8)
        hex_code = bgr_to_hex(bgr)
        c.drawString(x + swatch_size + 5, y - swatch_size + 10, hex_code)
