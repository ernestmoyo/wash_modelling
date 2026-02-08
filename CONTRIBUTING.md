# Contributing to DarWASH Risk

Thank you for your interest in contributing to DarWASH Risk. This project benefits enormously from domain expertise across WASH engineering, spatial epidemiology, data science, and local knowledge of Dar es Salaam.

## How to Contribute

### Reporting Issues

- Use [GitHub Issues](https://github.com/ernestmoyo/wash_modelling/issues) to report bugs, request features, or flag data quality concerns.
- For bug reports, include: steps to reproduce, expected vs actual behaviour, Python version, and OS.
- For data issues, describe the variable, spatial unit, and source affected.

### Submitting Changes

1. **Fork** the repository and create a feature branch from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Install** in development mode:
   ```bash
   pip install -e ".[dev]"
   ```

3. **Write tests** for any new functionality in the `tests/` directory.

4. **Run the test suite** before submitting:
   ```bash
   pytest tests/ -v
   ```

5. **Run linting and formatting**:
   ```bash
   ruff check src/ tests/
   ruff format src/ tests/
   ```

6. **Commit** with clear, descriptive messages:
   ```bash
   git commit -m "Add flood exposure covariate to risk index"
   ```

7. **Push** and open a pull request against `main`.

### Pull Request Guidelines

- Keep PRs focused on a single change. Split unrelated work into separate PRs.
- Reference any related issues (e.g., "Closes #42").
- Include a summary of *what* changed and *why*.
- Add or update tests as appropriate.
- Update documentation if you change public APIs, config schemas, or model behaviour.

## Priority Contribution Areas

We are particularly looking for help in these areas:

### Data

- Ward-level WASH service data for Dar es Salaam (water continuity, piped coverage, sanitation type).
- Health facility diarrhoeal consultation records for model validation.
- Fecal sludge management coverage and informal dumping hotspot data.
- Flood-prone zone delineation and drainage quality assessments.

### Modelling

- Alternative spatial priors (BYM2, Gaussian Process with Matern kernel).
- Non-stationary spatial effects for heterogeneous urban environments.
- Temporal model extensions (seasonal diarrhoea patterns).
- Model validation frameworks and cross-validation strategies.

### Engineering

- Data pipeline robustness (handling missing wards, partial time series).
- Dashboard frontend components (Mapbox GL / Leaflet integration).
- Vector tile generation and optimisation.
- CI/CD pipeline improvements.

### Documentation and Outreach

- Swahili translation of key documentation.
- Case studies and worked examples.
- Training materials for DAWASA/Ministry staff.

## Code Standards

- **Python 3.10+** with type hints for public functions.
- **Ruff** for linting and formatting (configuration in `pyproject.toml`).
- **pytest** for testing. Aim for meaningful coverage of core logic; we value clear tests over 100% line coverage.
- **Docstrings** in Google style for public functions and classes.
- **YAML** for configuration; **GeoJSON** as the primary spatial interchange format.

## Data Handling

- **Never commit raw data** to the repository. Raw data belongs in `data/raw/` which is git-ignored.
- Document data sources and access procedures in `docs/DATA_DICTIONARY.md`.
- Use configuration files to specify data paths so the pipeline is portable.
- Include small synthetic test datasets in `tests/test_data/` for CI.

## Code of Conduct

We are committed to providing a welcoming and inclusive experience for everyone. Please:

- Be respectful and constructive in all interactions.
- Welcome newcomers and help them get oriented.
- Focus on the work, not the person.
- Respect the lived experience and local knowledge that contributors bring.

Unacceptable behaviour includes harassment, personal attacks, and dismissive comments. Maintainers reserve the right to remove contributions or ban contributors who violate these principles.

## Getting Help

- Open a [Discussion](https://github.com/ernestmoyo/wash_modelling/discussions) for questions about architecture, modelling approach, or data strategy.
- Contact the maintainers directly at [ernest@7squareinc.com](mailto:ernest@7squareinc.com) for sensitive topics or partnership enquiries.

## Recognition

All contributors will be acknowledged in the project's CHANGELOG and, for substantial contributions, in published outputs. We believe in recognising every form of contribution -- code, data, documentation, domain review, and community support.

---

Thank you for helping improve WASH outcomes in Dar es Salaam.
