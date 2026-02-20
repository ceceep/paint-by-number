import os
import cv2
import numpy as np
import json

from .config import PipelineConfig
from .processing.quantize import quantize_colors
from .processing.segment import generate_superpixels
from .processing.regions import build_region_map, merge_small_regions, compute_region_metadata
from .processing.boundaries import extract_boundaries
from .processing.render import render_coloring_page, render_preview
from .processing.pdf_gen import generate_pdf


def run_pipeline(img: np.ndarray, job_dir: str, config: PipelineConfig) -> dict:
    """
    Run the complete paint-by-number pipeline.

    Args:
        img: Input image in BGR format
        job_dir: Directory to save output files
        config: Pipeline configuration

    Returns:
        Dictionary with pipeline results and metadata
    """
    os.makedirs(job_dir, exist_ok=True)

    h, w = img.shape[:2]

    # Save original
    cv2.imwrite(os.path.join(job_dir, 'original.png'), img)

    # Step 1: Bilateral filter for smoothing
    smoothed = cv2.bilateralFilter(
        img,
        config.smoothing_diameter,
        config.smoothing_sigma_color,
        config.smoothing_sigma_space
    )

    # Step 2: Color quantization
    palette_lab, palette_bgr, color_labels = quantize_colors(
        smoothed,
        config.num_colors,
        config.kmeans_max_iter
    )

    # Create quantized image for preview
    quantized = palette_bgr[color_labels]
    cv2.imwrite(os.path.join(job_dir, 'quantized.png'), quantized)

    # Step 3: Generate superpixels
    superpixels = generate_superpixels(
        smoothed,
        config.n_segments,
        config.compactness,
        config.sigma
    )

    # Step 4: Build region map
    region_map, region_colors = build_region_map(
        superpixels,
        color_labels,
        config.min_region_area
    )

    # Step 5: Merge small regions
    region_map, region_colors = merge_small_regions(
        region_map,
        region_colors,
        config.merge_threshold
    )

    # Step 6: Compute region metadata
    region_meta = compute_region_metadata(region_map, region_colors)

    # Step 7: Extract boundaries
    boundaries = extract_boundaries(region_map)

    # Step 8: Render coloring page
    coloring_page = render_coloring_page(
        boundaries,
        region_meta,
        config,
        h, w
    )
    cv2.imwrite(os.path.join(job_dir, 'coloring_page.png'), coloring_page)

    # Step 9: Render preview
    preview = render_preview(coloring_page)
    cv2.imwrite(os.path.join(job_dir, 'preview.png'), preview)

    # Step 10: Generate PDF
    pdf_path = os.path.join(job_dir, 'result.pdf')
    generate_pdf(coloring_page, palette_bgr, pdf_path, config)

    # Save metadata
    metadata = {
        'status': 'completed',
        'num_colors': int(config.num_colors),
        'num_regions': len(region_meta),
        'original_size': [w, h],
        'output_size': list(coloring_page.shape[:2][::-1])
    }

    with open(os.path.join(job_dir, 'metadata.json'), 'w') as f:
        json.dump(metadata, f)

    return metadata
