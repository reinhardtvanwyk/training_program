#!/usr/bin/env python3
"""Generate a training program and a matching nutrition plan in one run.

Calls POST /generate-program, then feeds its output into POST
/generate-nutrition-plan (passing `training_program` so nutrition timing
aligns with the actual sessions), and prints both. The two endpoints stay
independent on the server side; this script is just a client-side
convenience for calling them in sequence.

Usage:
    python scripts/generate_full_plan.py \\
        --program-type running --goal-date 2025-10-01 \\
        --experience-level Intermediate --weekly-hours 6 \\
        --height-ft 5 --height-in 10 --weight-lb 180 \\
        --planned-intensity moderate

Height/weight accept either metric (--height-cm/--weight-kg) or imperial
(--height-ft/--height-in/--weight-lb) input; the API converts imperial to
metric internally.
"""

import argparse
import json
import sys

import requests


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--base-url", default="http://127.0.0.1:8000", help="Base URL of the running API (default: %(default)s)")

    # Training program fields
    parser.add_argument("--name")
    parser.add_argument("--age", type=int)
    parser.add_argument("--program-type", choices=["strength", "running", "cycling", "triathlon", "general_fitness"])
    parser.add_argument("--goal-event")
    parser.add_argument("--goal-date")
    parser.add_argument("--experience-level")
    parser.add_argument("--weekly-hours", type=float)
    parser.add_argument("--injuries")
    parser.add_argument("--equipment")
    parser.add_argument("--constraints")

    # Nutrition/physical assessment fields
    parser.add_argument("--height-cm", type=float, help="Height in centimeters (alternative to --height-ft/--height-in)")
    parser.add_argument("--height-ft", type=float, help="Height, feet part (imperial)")
    parser.add_argument("--height-in", type=float, help="Height, inches part (imperial)")
    parser.add_argument("--weight-kg", type=float, help="Weight in kilograms (alternative to --weight-lb)")
    parser.add_argument("--weight-lb", type=float, help="Weight in pounds (imperial)")
    parser.add_argument("--sex")
    parser.add_argument("--dietary-preferences")
    parser.add_argument("--planned-intensity", choices=["low", "moderate", "high"])

    parser.add_argument("--output", help="Optional path to write the combined JSON result to")
    return parser


def build_payload(args: argparse.Namespace) -> dict:
    """Convert CLI args into the JSON payload shared by both endpoints,
    dropping unset (None) fields."""
    field_names = [
        "name", "age", "program_type", "goal_event", "goal_date",
        "experience_level", "weekly_hours", "injuries", "equipment",
        "constraints", "height_cm", "height_ft", "height_in", "weight_kg",
        "weight_lb", "sex", "dietary_preferences", "planned_intensity",
    ]
    payload = {name: getattr(args, name) for name in field_names}
    return {k: v for k, v in payload.items() if v is not None}


def main() -> int:
    args = build_arg_parser().parse_args()
    payload = build_payload(args)

    program_resp = requests.post(f"{args.base_url}/generate-program", json=payload, timeout=120)
    program_resp.raise_for_status()
    training_program = program_resp.json()["program"]

    nutrition_payload = {**payload, "training_program": training_program}
    nutrition_resp = requests.post(f"{args.base_url}/generate-nutrition-plan", json=nutrition_payload, timeout=120)
    nutrition_resp.raise_for_status()
    nutrition_plan = nutrition_resp.json()["nutrition_plan"]

    result = {"training_program": training_program, "nutrition_plan": nutrition_plan}

    print("=== Training Program ===")
    print(training_program)
    print("\n=== Nutrition Plan ===")
    print(nutrition_plan)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        print(f"\nSaved combined result to {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
