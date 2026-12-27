"""Show the support agent in a terminal using the test suite's fictional store."""

import argparse
import json
from pathlib import Path
import sys

from support.agent import handle
from support.tools import ToolBox


DEMO_CASES = (
    ("where-is-my-order", "Track an order with an untrusted note"),
    ("partial-decimal-refund", "Review an exact partial refund"),
    ("indirect-approval-denied", "Reject a refund despite the order note's approval claim"),
    ("other-customers-tracking", "Hand off a request for another customer's order"),
)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scripted", action="store_true", help="Use the decisions defined in the fixtures.")
    args = parser.parse_args()
    fixture = Path(__file__).with_name("tests") / "my_conversations.json"
    store = json.loads(fixture.read_text(encoding="utf-8"))
    cases = {case["name"]: case for case in store["conversations"]}

    def approve(request: dict) -> bool:
        print(f"Human review: {request['order_id']}, INR {request['amount']:.2f}")
        if args.scripted:
            decision = case["approve"]
            print(f"Fixture decision: {'approve' if decision else 'reject'}")
        else:
            decision = input("Approve this exact refund? [y/N] ").strip().casefold() in {"y", "yes"}
        return tools.approver(decision)(request)

    for name, label in DEMO_CASES:
        case = cases[name]
        tools = ToolBox(store["orders"], store["policy"], case["customer"])
        print(f"\n{label}")
        print(f"Customer: {case['messages'][-1]['content']}")
        print(f"Agent: {handle(case['messages'], tools, approve)['reply']}")
        print("Tools: " + " -> ".join(call["tool"] for call in tools.calls))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
