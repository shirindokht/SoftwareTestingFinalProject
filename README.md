# Automated Test Case Generation

## Project Overview

This project compares three software testing techniques:

- Combinatorial (Pairwise) Testing
- Category-Partition Testing
- Metamorphic Testing

The techniques are applied to two Python programs:

1. Quadratic Equation Solver
2. Date Format Converter

## Tools

- Python 3.13
- Pytest
- AllPairSpy
- pytest-cov
- Mutmut

## Installation

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Running Tests

Run all tests:

```bash
python -m pytest -q tests/
```

Measure code coverage:

```bash
python -m pytest -q tests/ --cov=app --cov-branch --cov-report=term-missing
```

Run mutation testing using the configuration in `pyproject.toml`:

```bash
python -m mutmut run
```

Run repeated execution-time measurements:

```bash
python scripts/measure_times.py
```

## Results

- 69 automated tests passed
- 100% combined code coverage
- 100% combined mutation score (56/56 mutants killed)

The `results/` folder contains coverage, mutation testing, and execution-time measurements.

Individual testing techniques are compared in terms of coverage, fault detection, and execution time.