"""Command-line interface for urgentcaremap-cli."""
from __future__ import annotations
import argparse
import json
import sys

from . import __version__
from .client import UrgentCareClient


def cmd_find(args):
    client = UrgentCareClient()
    clinics = client.find_clinics(args.state, args.city)

    if args.json:
        print(json.dumps(clinics, indent=2))
        return

    if not clinics:
        print(f"No clinics found in {args.city}, {args.state}", file=sys.stderr)
        return

    print(f"Found {len(clinics)} urgent care clinics in {args.city}, {args.state}:\n")
    for c in clinics[: args.limit]:
        rating = f"★ {c['rating']}" if c.get("rating") else ""
        network = f"  ({c['network']})" if c.get("network") and c["network"] != "Independent" else ""
        print(f"• {c['name']}{network}")
        print(f"  📍 {c.get('address', 'N/A')}")
        if c.get("phone"):
            print(f"  📞 {c['phone']}")
        if rating:
            print(f"  {rating} ({c.get('reviews_count', 0)} reviews)")
        if c.get("url"):
            print(f"  🔗 {c['url']}")
        print()


def cmd_nearest(args):
    client = UrgentCareClient()
    clinics = client.find_nearest(args.lat, args.lon, args.state, args.city, limit=args.limit)

    if args.json:
        print(json.dumps(clinics, indent=2))
        return

    print(f"Nearest urgent cares to ({args.lat}, {args.lon}):\n")
    for c in clinics:
        print(f"• {c['name']}")
        print(f"  📏 {c['distance_km']:.2f} km away")
        print(f"  📍 {c.get('address', 'N/A')}")
        if c.get("phone"):
            print(f"  📞 {c['phone']}")
        print()


def cmd_states(args):
    client = UrgentCareClient()
    states = client.list_states()

    if args.json:
        print(json.dumps(states, indent=2))
        return

    print(f"{'STATE':<25} {'CITIES':>8} {'CLINICS':>10}")
    print("-" * 50)
    for s in states:
        print(f"{s['name']:<25} {s['city_count']:>8} {s['clinic_count']:>10}")


def cmd_cities(args):
    client = UrgentCareClient()
    cities = client.cities_in_state(args.state) if args.state else client.list_cities()

    if args.json:
        print(json.dumps(cities, indent=2))
        return

    for c in cities:
        slug = c.get("slug", "")
        count = c.get("clinic_count", 0)
        print(f"  {slug:<30} {count:>4} clinics")


def cmd_stats(args):
    client = UrgentCareClient()
    stats = client.get_stats()
    if args.json:
        print(json.dumps(stats, indent=2))
        return
    print("urgentcaremap.health — Site Statistics")
    print("=" * 50)
    cov = stats["coverage"]
    print(f"Total clinics:    {cov['total_clinics']:>10,}")
    print(f"Total cities:     {cov['total_cities']:>10,}")
    print(f"Total states:     {cov['total_states']:>10,}")
    print(f"Total networks:   {cov['total_networks']:>10,}")
    print(f"Total reviews:    {cov['total_user_reviews']:>10,}")
    print()
    q = stats["data_quality"]
    print(f"Average rating:   {q.get('average_rating', 'N/A')}")
    print(f"Phone coverage:   {q['phone_coverage_pct']}%")
    print(f"Hours coverage:   {q['hours_coverage_pct']}%")
    print(f"Website coverage: {q['website_coverage_pct']}%")


def main():
    parser = argparse.ArgumentParser(
        prog="urgentcaremap",
        description="Find urgent care clinics in the US — uses urgentcaremap.health API",
        epilog="Source: https://urgentcaremap.health  License: MIT",
    )
    parser.add_argument("--version", action="version", version=f"urgentcaremap {__version__}")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_find = sub.add_parser("find", help="Find clinics in a city")
    p_find.add_argument("state", help="State slug (e.g., 'massachusetts')")
    p_find.add_argument("city", help="City slug (e.g., 'boston')")
    p_find.add_argument("--limit", type=int, default=10, help="Max results (default: 10)")
    p_find.set_defaults(func=cmd_find)

    p_near = sub.add_parser("nearest", help="Find nearest clinics by lat/lon")
    p_near.add_argument("lat", type=float, help="Latitude")
    p_near.add_argument("lon", type=float, help="Longitude")
    p_near.add_argument("state", help="State slug")
    p_near.add_argument("city", help="City slug")
    p_near.add_argument("--limit", type=int, default=5)
    p_near.set_defaults(func=cmd_nearest)

    p_states = sub.add_parser("states", help="List all states with city/clinic counts")
    p_states.set_defaults(func=cmd_states)

    p_cit = sub.add_parser("cities", help="List cities in a state (or all)")
    p_cit.add_argument("--state", help="State slug (optional)")
    p_cit.set_defaults(func=cmd_cities)

    p_stats = sub.add_parser("stats", help="Show site-wide statistics")
    p_stats.set_defaults(func=cmd_stats)

    args = parser.parse_args()
    try:
        args.func(args)
    except RuntimeError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
