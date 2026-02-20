from dataclasses import dataclass


@dataclass
class PipelineConfig:
    """Configuration for the paint-by-number pipeline."""

    # Color quantization
    num_colors: int = 30
    kmeans_max_iter: int = 50

    # Superpixel segmentation
    n_segments: int = 800
    compactness: float = 20.0
    sigma: float = 1.0

    # Region processing
    min_region_area: int = 80
    merge_threshold: int = 200
    min_label_area: int = 150

    # Image processing
    max_dimension: int = 1200
    smoothing_diameter: int = 9
    smoothing_sigma_color: float = 75.0
    smoothing_sigma_space: float = 75.0

    # Rendering
    render_scale: int = 3
    boundary_thickness: int = 1
    font_scale_base: float = 0.35

    # PDF output
    page_size: str = "letter"
    margin_inches: float = 0.5
    legend_columns: int = 6
