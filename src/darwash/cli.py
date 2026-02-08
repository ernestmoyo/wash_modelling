"""Command-line interface for DarWASH Risk pipeline."""

import click

from darwash import __version__


@click.group()
@click.version_option(version=__version__)
def main():
    """DarWASH Risk -- Spatial WASH Risk Surface Modelling for Dar es Salaam."""


@main.group()
def data():
    """Data ingestion and preparation commands."""


@data.command()
@click.option("--config", "-c", required=True, help="Path to YAML configuration file.")
def prepare(config):
    """Validate and prepare raw data for modelling."""
    click.echo(f"Preparing data with config: {config}")
    from darwash.data.prepare import run_prepare

    run_prepare(config)


@main.group()
def covariates():
    """Covariate construction commands."""


@covariates.command()
@click.option("--config", "-c", required=True, help="Path to YAML configuration file.")
def build(config):
    """Build covariate matrix from prepared data."""
    click.echo(f"Building covariates with config: {config}")
    from darwash.data.covariates import run_build_covariates

    run_build_covariates(config)


@main.group()
def model():
    """Model fitting and prediction commands."""


@model.command()
@click.option("--config", "-c", required=True, help="Path to YAML configuration file.")
def fit(config):
    """Fit the spatial risk model."""
    click.echo(f"Fitting model with config: {config}")
    from darwash.model.poisson import run_fit

    run_fit(config)


@model.command()
@click.option("--output-dir", "-o", required=True, help="Output directory for predictions.")
@click.option("--config", "-c", default=None, help="Path to YAML configuration file.")
def predict(output_dir, config):
    """Generate risk surface predictions."""
    click.echo(f"Generating predictions to: {output_dir}")
    from darwash.model.scenarios import run_predict

    run_predict(output_dir, config)


@main.group()
def export():
    """Export commands for dashboard integration."""


@export.command()
@click.option("--format", "-f", type=click.Choice(["geojson", "geotiff", "pmtiles", "csv"]),
              default="geojson", help="Output format.")
@click.option("--output-dir", "-o", required=True, help="Output directory.")
def tiles(format, output_dir):
    """Export risk surface as map tiles or spatial files."""
    click.echo(f"Exporting {format} to: {output_dir}")
    from darwash.export.tiles import run_export_tiles

    run_export_tiles(format, output_dir)


if __name__ == "__main__":
    main()
