# AtlasWealth — Autonomous Portfolio Management System

**Challenge:** Yubi Engineering Campus Challenge  
**Problem ID:** 5  
**Problem:** Autonomous Portfolio Management System  
**Candidate Name:**Prajjwal Joshi
**Institute Name:**VIT Vellore
**Roll Number:** 23BKT0072 
**GitHub Repository:** https://github.com/Vasucodemaster/atlaswealth 
**Frozen Commit SHA:**11fe9d7621d80e93c59ec2edb82b1949d67d8ef2


## 1. Problem Definition

AtlasWealth addresses autonomous portfolio management across 50 distinct client accounts over a simulated two-year period. Each client has individual investment requirements and risk characteristics. The system aims to generate portfolio allocations while respecting client-specific mandates and compliance constraints.

## 2. Solution Approach

The system generates client accounts, processes simulated market observations, calculates portfolio allocations, validates mandates, performs compliance checks, and evaluates portfolio performance.

The simulation supports multiple accounts and configurable periods. A fixed random seed enables reproducible experiments.

## 3. User Interface Design

The current implementation uses a command-line interface to configure and execute portfolio simulations. A graphical interface is not part of the current submission.

## 4. System Architecture & Technical Approach

AtlasWealth uses Python, NumPy, and CVXPY. Its modular architecture separates account generation, domain models, market simulation, portfolio optimization, analytics, compliance, performance calculations, and simulation orchestration.

The optimizer formulates portfolio allocation as a constrained optimization problem. CVXPY is used to express and solve the allocation problem under the implemented investment constraints.

## 5. Invariants, Concurrency & Edge Conditions

The project includes automated tests covering domain models, account generation, market simulation, optimization, analytics, compliance, and portfolio simulation.

Mandate validation and compliance checks are separated from optimization. This allows proposed allocations to be evaluated against constraints independently.

The current simulation executes sequentially. Distributed execution and production-grade concurrency controls are not claimed.

## 6. Empirical Benchmarks & Performance Metrics

The current automated test suite contains 44 passing tests in the development environment.

A simulation has been executed with 50 client accounts over 24 months using a fixed random seed. The simulation produces account-level portfolio values and cumulative returns.

The results use synthetic market data and should not be interpreted as live-market performance. Production throughput and latency benchmarks have not been established.

## 7. Trade-Off Analysis & Scalability Limits

A modular Python architecture makes financial calculations, optimization, and compliance independently testable. Synthetic data enables repeatable experiments without external market-data dependencies.

At larger account counts, repeated optimization and portfolio calculations may become computational bottlenecks. Future improvements could include parallel processing, persistent storage, real market-data integration, and monitoring.

## 8. AI Assistance Audit Log

AI assistance was used for code suggestions, debugging guidance, test design, and documentation. Generated suggestions were reviewed and tested by the candidate.

**Development example:** [Describe one actual AI-generated mistake or flawed assumption encountered during development, how you identified it, and how you corrected and tested it.]
