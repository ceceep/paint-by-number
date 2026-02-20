import numpy as np


def extract_boundaries(region_map: np.ndarray) -> np.ndarray:
    """
    Extract region boundaries using vectorized shift comparisons.

    Args:
        region_map: Integer region map

    Returns:
        Binary boundary mask as uint8 (255 = boundary, 0 = interior)
    """
    h, w = region_map.shape

    # Create boundary mask
    boundary = np.zeros((h, w), dtype=np.uint8)

    # Compare with right neighbor
    right_diff = np.zeros((h, w), dtype=bool)
    right_diff[:, :-1] = region_map[:, :-1] != region_map[:, 1:]

    # Compare with bottom neighbor
    bottom_diff = np.zeros((h, w), dtype=bool)
    bottom_diff[:-1, :] = region_map[:-1, :] != region_map[1:, :]

    # Mark edges where neighbors differ
    boundary[right_diff] = 255
    boundary[bottom_diff] = 255

    # Also mark shifted positions
    boundary[:, 1:][right_diff[:, :-1]] = 255
    boundary[1:, :][bottom_diff[:-1, :]] = 255

    return boundary
