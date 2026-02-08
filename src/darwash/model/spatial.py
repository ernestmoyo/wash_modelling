"""Spatial random effects: ICAR and BYM2 priors."""

import numpy as np
from libpysal.weights import Queen


def build_adjacency_matrix(gdf):
    """Build a binary adjacency matrix from ward polygons using queen contiguity.

    Args:
        gdf: GeoDataFrame with ward boundary polygons.

    Returns:
        Tuple of (adjacency matrix as numpy array, libpysal weights object).
    """
    w = Queen.from_dataframe(gdf, use_index=False)
    n = len(gdf)
    W = np.zeros((n, n), dtype=np.float64)
    for i in range(n):
        for j in w.neighbors[i]:
            W[i, j] = 1.0
    return W, w


def build_node_adjacency_lists(W):
    """Convert adjacency matrix to node and edge lists for PyMC ICAR.

    Args:
        W: Binary adjacency matrix (n x n).

    Returns:
        Dictionary with 'node1', 'node2' (edge lists) and 'n_edges'.
    """
    node1, node2 = [], []
    n = W.shape[0]
    for i in range(n):
        for j in range(i + 1, n):
            if W[i, j] > 0:
                node1.append(i)
                node2.append(j)
    return {
        "node1": np.array(node1),
        "node2": np.array(node2),
        "n_edges": len(node1),
    }
