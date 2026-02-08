"""Summary statistics and report generation."""

import pandas as pd


def generate_ward_summary(
    wards_df: pd.DataFrame,
    risk_col: str = "risk_score",
    top_n: int = 10,
) -> str:
    """Generate a text summary of the risk surface.

    Args:
        wards_df: DataFrame with ward-level risk scores and attributes.
        risk_col: Column name for the risk score.
        top_n: Number of highest-risk wards to list.

    Returns:
        Formatted summary string.
    """
    lines = []
    lines.append("=" * 60)
    lines.append("DarWASH Risk Surface Summary")
    lines.append("=" * 60)
    lines.append("")
    lines.append(f"Total wards: {len(wards_df)}")
    lines.append(f"Mean risk score: {wards_df[risk_col].mean():.1f}")
    lines.append(f"Median risk score: {wards_df[risk_col].median():.1f}")
    lines.append(f"Std deviation: {wards_df[risk_col].std():.1f}")
    lines.append(f"Min: {wards_df[risk_col].min():.1f}")
    lines.append(f"Max: {wards_df[risk_col].max():.1f}")
    lines.append("")

    # Category distribution
    if "risk_category" in wards_df.columns:
        lines.append("Risk category distribution:")
        counts = wards_df["risk_category"].value_counts()
        for cat, count in counts.items():
            lines.append(f"  {cat}: {count} wards ({count/len(wards_df)*100:.0f}%)")
        lines.append("")

    # Top N highest-risk wards
    top = wards_df.nlargest(top_n, risk_col)
    lines.append(f"Top {top_n} highest-risk wards:")
    for _, row in top.iterrows():
        name = row.get("ward_name", row.name)
        district = row.get("district", "")
        score = row[risk_col]
        lines.append(f"  {name} ({district}): {score:.1f}")

    lines.append("")
    lines.append("=" * 60)

    return "\n".join(lines)
