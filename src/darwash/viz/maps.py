"""Static map generation for reports and presentations."""

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np


def plot_risk_surface(
    wards: gpd.GeoDataFrame,
    risk_col: str = "risk_score",
    title: str = "WASH Enteric Risk Surface -- Dar es Salaam",
    cmap: str = "RdYlGn_r",
    figsize: tuple = (12, 14),
    output_path: str | None = None,
):
    """Plot the ward-level risk surface as a choropleth map.

    Args:
        wards: GeoDataFrame with ward boundaries and risk scores.
        risk_col: Column name for risk scores.
        title: Map title.
        cmap: Matplotlib colormap name.
        figsize: Figure size (width, height).
        output_path: If provided, save the figure to this path.
    """
    fig, ax = plt.subplots(1, 1, figsize=figsize)

    wards.plot(
        column=risk_col,
        cmap=cmap,
        linewidth=0.5,
        edgecolor="0.5",
        legend=True,
        legend_kwds={
            "label": "Risk Score (0-100)",
            "orientation": "horizontal",
            "shrink": 0.6,
            "pad": 0.02,
        },
        ax=ax,
        vmin=0,
        vmax=100,
    )

    ax.set_title(title, fontsize=16, fontweight="bold", pad=20)
    ax.set_axis_off()

    # Add attribution
    fig.text(
        0.5, 0.02,
        "DarWASH Risk | 7Square Inc | Data: DAWASA, NBS, DHIS2",
        ha="center", fontsize=9, color="gray",
    )

    plt.tight_layout()

    if output_path:
        fig.savefig(output_path, dpi=300, bbox_inches="tight")
        print(f"Map saved to {output_path}")

    return fig, ax


def plot_driver_comparison(
    wards: gpd.GeoDataFrame,
    driver_cols: list[str],
    figsize: tuple = (20, 10),
    output_path: str | None = None,
):
    """Plot side-by-side maps of individual risk drivers.

    Args:
        wards: GeoDataFrame with ward data.
        driver_cols: List of covariate column names to plot.
        figsize: Figure size.
        output_path: If provided, save the figure.
    """
    n = len(driver_cols)
    fig, axes = plt.subplots(1, n, figsize=figsize)
    if n == 1:
        axes = [axes]

    for ax, col in zip(axes, driver_cols):
        if col in wards.columns:
            wards.plot(
                column=col,
                cmap="RdYlGn_r",
                linewidth=0.3,
                edgecolor="0.7",
                legend=True,
                ax=ax,
            )
            ax.set_title(col.replace("_", " ").title(), fontsize=12)
        ax.set_axis_off()

    plt.suptitle("Risk Drivers by Ward", fontsize=16, fontweight="bold")
    plt.tight_layout()

    if output_path:
        fig.savefig(output_path, dpi=300, bbox_inches="tight")

    return fig, axes
