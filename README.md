# AtlasWealth
### Autonomous Portfolio Management System

**Yubi Engineering Campus Challenge — Problem Statement 5**

## 1. Overview

AtlasWealth is an autonomous portfolio management and simulation system designed to manage multiple client portfolios under different investment mandates and risk profiles.

The system simulates 50 distinct client accounts over a 24-month period. It combines portfolio optimization, market simulation, mandate validation, compliance checks, and performance analytics.

## 2. Problem Statement

Autonomous portfolio management requires handling different client requirements, risk profiles, investment constraints, and changing market conditions.

A portfolio allocation suitable for one client may not be suitable for another. AtlasWealth aims to generate account-specific portfolio allocations while evaluating them against defined constraints.

## 3. System Architecture

The project is divided into the following modules:

| Module | Responsibility |
|---|---|
| `accounts.py` | Client account generation |
| `domain.py` | Core domain models and types |
| `market.py` | Market observations and simulation |
| `optimizer.py` | Portfolio optimization |
| `analytics.py` | Mandate validation and analytics |
| `compliance.py` | Compliance validation |
| `performance.py` | Portfolio performance calculations |
| `portfolio_simulation.py` | Multi-account portfolio simulation |
| `main.py` | Application entry point |

## 4. Technology Stack

- Python 3.12+
- NumPy 2.2.6
- CVXPY 1.7.3
- pytest 8.3.5

Dependencies are pinned in `pyproject.toml`.

## 5. Installation

Create and activate a virtual environment:

```bash
python3.12 -m venv venv
source venv/bin/activate
