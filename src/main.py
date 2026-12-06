
import argparse
import sys

from src.services.triage_service import triage_ticket


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Nubbix AI Support - Ticket Classification"
    )

    parser.add_argument(
        "ticket",
        nargs="?",
        help="Customer support ticket to classify."
    )

    args = parser.parse_args()

    try:
        ticket = args.ticket

        if not ticket:
            print("Nubbix AI Support")
            print("-" * 30)
            ticket = input("Enter customer support ticket: ")

        result = triage_ticket(ticket)

        print("\nClassification result:")
        print(result.model_dump_json(indent=2))

    except (ValueError, TypeError) as error:
        print(f"\nInput or validation error: {error}", file=sys.stderr)
        sys.exit(1)

    except Exception as error:
        print(f"\nUnexpected error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
