import numpy as np
import cv2
from collections import Counter


def build_region_map(superpixel_map: np.ndarray, color_labels: np.ndarray, min_area: int) -> tuple:
    """
    Build region map by combining superpixels with color labels.

    Args:
        superpixel_map: Superpixel segmentation map
        color_labels: Color label for each pixel
        min_area: Minimum area for a region to be kept

    Returns:
        Tuple of (region_map, region_color_indices)
        - region_map: Integer map of region IDs (0 = unassigned)
        - region_color_indices: Dict mapping region_id -> color_index
    """
    h, w = superpixel_map.shape
    max_color = color_labels.max()

    # Create combined key: superpixel_id * (max_color + 1) + color_idx
    combined = superpixel_map.astype(np.int64) * (max_color + 1) + color_labels.astype(np.int64)

    region_map = np.zeros((h, w), dtype=np.int32)
    region_color_indices = {}
    current_region_id = 1

    # Process each unique combination
    unique_keys = np.unique(combined)

    for key in unique_keys:
        # Extract color index from key
        color_idx = int(key % (max_color + 1))

        # Create mask for this combination
        mask = (combined == key).astype(np.uint8)

        # Find connected components
        num_labels, labels, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)

        # Assign region IDs to components meeting minimum area
        for label_id in range(1, num_labels):
            area = stats[label_id, cv2.CC_STAT_AREA]

            if area >= min_area:
                region_map[labels == label_id] = current_region_id
                region_color_indices[current_region_id] = color_idx
                current_region_id += 1

    return region_map, region_color_indices


def merge_small_regions(region_map: np.ndarray, region_color_indices: dict, merge_threshold: int) -> tuple:
    """
    Merge small regions into their largest neighboring region.

    Args:
        region_map: Input region map
        region_color_indices: Dict mapping region_id -> color_index
        merge_threshold: Regions smaller than this are merged

    Returns:
        Tuple of (merged_region_map, merged_region_color_indices)
    """
    merged_map = region_map.copy()
    merged_colors = region_color_indices.copy()

    # Calculate areas for all regions
    region_ids = list(merged_colors.keys())
    region_areas = {}

    for rid in region_ids:
        region_areas[rid] = np.sum(merged_map == rid)

    # Sort small regions by area (ascending)
    small_regions = [(rid, area) for rid, area in region_areas.items() if area < merge_threshold]
    small_regions.sort(key=lambda x: x[1])

    kernel = np.ones((5, 5), np.uint8)

    for rid, _ in small_regions:
        if rid not in merged_colors:
            continue

        mask = (merged_map == rid).astype(np.uint8)
        if mask.sum() == 0:
            continue

        # Dilate to find neighbors
        dilated = cv2.dilate(mask, kernel, iterations=1)
        neighbor_mask = dilated - mask

        # Find neighboring region IDs
        neighbor_ids = merged_map[neighbor_mask > 0]
        neighbor_ids = neighbor_ids[neighbor_ids > 0]
        neighbor_ids = neighbor_ids[neighbor_ids != rid]

        if len(neighbor_ids) == 0:
            continue

        # Find most common neighbor
        counter = Counter(neighbor_ids)
        most_common_neighbor = counter.most_common(1)[0][0]

        # Merge into neighbor
        merged_map[merged_map == rid] = most_common_neighbor
        del merged_colors[rid]

    # Compact region IDs to 1..N
    unique_regions = np.unique(merged_map)
    unique_regions = unique_regions[unique_regions > 0]

    id_mapping = {old_id: new_id for new_id, old_id in enumerate(sorted(unique_regions), start=1)}

    compacted_map = np.zeros_like(merged_map)
    compacted_colors = {}

    for old_id, new_id in id_mapping.items():
        compacted_map[merged_map == old_id] = new_id
        if old_id in merged_colors:
            compacted_colors[new_id] = merged_colors[old_id]

    return compacted_map, compacted_colors


def compute_region_metadata(region_map: np.ndarray, region_color_indices: dict) -> dict:
    """
    Compute metadata (centroid, area, bbox) for each region.

    Args:
        region_map: Region map
        region_color_indices: Dict mapping region_id -> color_index

    Returns:
        Dict mapping region_id -> {centroid, area, bbox, color_idx}
    """
    metadata = {}

    for region_id, color_idx in region_color_indices.items():
        mask = (region_map == region_id).astype(np.uint8)
        area = np.sum(mask)

        if area == 0:
            continue

        # Compute moments for centroid
        moments = cv2.moments(mask)

        if moments['m00'] > 0:
            cx = int(moments['m10'] / moments['m00'])
            cy = int(moments['m01'] / moments['m00'])
        else:
            # Fallback: use first pixel
            ys, xs = np.where(mask > 0)
            cx, cy = xs[0], ys[0]

        # Check if centroid is inside region
        h, w = region_map.shape
        cx = max(0, min(cx, w - 1))
        cy = max(0, min(cy, h - 1))

        if mask[cy, cx] == 0:
            # Centroid outside region - find interior point using distance transform
            dist = cv2.distanceTransform(mask, cv2.DIST_L2, 5)
            max_loc = np.unravel_index(np.argmax(dist), dist.shape)
            cy, cx = max_loc

        # Compute bounding box
        ys, xs = np.where(mask > 0)
        bbox = (xs.min(), ys.min(), xs.max(), ys.max())

        metadata[region_id] = {
            'centroid': (cx, cy),
            'area': int(area),
            'bbox': bbox,
            'color_idx': color_idx
        }

    return metadata
