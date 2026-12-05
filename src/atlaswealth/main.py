
import argparse
import json

from atlaswealth.portfolio_simulation import run_portfolio_simulation


def main():
    parser = argparse.ArgumentParser(
        description="AtlasWealth Autonomous Portfolio Management System"
    )

    parser.add_argument(
        "--accounts",
        type=int,
        default=50,
        help="Number of client accounts to simulate"
    )

    parser.add_argument(
        "--months",
        type=int,
        default=24,
        help="Simulation duration in months"
    )

    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility"
    )

    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Optional path to save the simulation report"
    )

    args = parser.parse_args()

    if args.accounts <= 0 or args.months <= 0:
        parser.error("--accounts and --months must be positive integers")

    print("\n" + "=" * 60)
    print("ATLASWEALTH - AUTONOMOUS PORTFOLIO MANAGEMENT")
    print("=" * 60)

    print(f"Client accounts : {args.accounts}")
    print(f"Simulation      : {args.months} months")
    print(f"Random seed     : {args.seed}")
    print("\nRunning portfolio simulation...\n")

    results = run_portfolio_simulation(
        account_count=args.accounts,
        months=args.months,
        seed=args.seed
    )

    report = json.dumps(results, indent=4, default=str)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as file:
            file.write(report)

        print(f"Report saved to: {args.output}")

    print("SIMULATION RESULTS")
    print("-" * 60)
    print(report)
    print("\nSimulation completed successfully.")


if __name__ == "__main__":
    main()
