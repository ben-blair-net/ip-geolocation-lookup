"""
ip_lookup.py

Command-line tool to query geolocation data for one or more IP addresses
using the ip-api.com REST API. Supports single lookups and bulk file input.
Results are logged to a timestamped CSV file.

Usage:
    Single IP:   python ip_lookup.py 8.8.8.8
    Bulk file:   python ip_lookup.py --file targets.txt

Dependencies: Python stdlib only (urllib, csv, json, argparse, datetime, logging)
"""

import argparse
import csv
import json
import logging
import sys
from datetime import datetime, timezone
from urllib.request import urlopen
from urllib.error import URLError, HTTPError


API_BASE_URL = "http://ip-api.com/json/"
API_FIELDS = "status,message,country,regionName,city,zip,isp,as,query"


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


def parse_args():
    """Parse command-line arguments.

    Returns:
        argparse.Namespace: Parsed arguments with 'ip' or 'file' attribute.
    """
    parser = argparse.ArgumentParser(
        description="Look up geolocation data for one or more IP addresses."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("ip", nargs="?", help="Single IP address to look up.")
    group.add_argument(
        "--file", metavar="FILE", help="Path to a text file with one IP per line."
    )
    return parser.parse_args()


def read_targets(filepath):
    """Read IP addresses from a text file, one per line.

    Args:
        filepath (str): Path to the targets file.

    Returns:
        list[str]: List of IP address strings, stripped of whitespace.
    """
    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            targets = [line.strip() for line in fh if line.strip()]
        logger.info("Loaded %d target(s) from %s", len(targets), filepath)
        return targets
    except FileNotFoundError:
        logger.error("Targets file not found: %s", filepath)
        sys.exit(1)


def query_ip(ip_address):
    """Query the ip-api.com API for geolocation data on a single IP.

    Args:
        ip_address (str): The IP address to look up.

    Returns:
        dict: Parsed JSON response from the API, or an error dict on failure.
    """
    url = f"{API_BASE_URL}{ip_address}?fields={API_FIELDS}"
    try:
        with urlopen(url, timeout=10) as response:
            raw = response.read().decode("utf-8")
            return json.loads(raw)
    except HTTPError as exc:
        logger.error("HTTP error for %s: %s", ip_address, exc)
        return {"status": "fail", "message": str(exc), "query": ip_address}
    except URLError as exc:
        logger.error("URL error for %s: %s", ip_address, exc)
        return {"status": "fail", "message": str(exc), "query": ip_address}


def build_result(raw):
    """Normalise a raw API response into a flat result dict.

    Args:
        raw (dict): Parsed JSON response from query_ip().

    Returns:
        dict: Flat dict with consistent keys for CSV output.
    """
    return {
        "ip": raw.get("query", ""),
        "status": raw.get("status", ""),
        "country": raw.get("country", ""),
        "region": raw.get("regionName", ""),
        "city": raw.get("city", ""),
        "zip": raw.get("zip", ""),
        "isp": raw.get("isp", ""),
        "asn": raw.get("as", ""),
        "error": raw.get("message", ""),
    }


def write_results(results):
    """Write result dicts to a timestamped CSV file.

    Args:
        results (list[dict]): List of result dicts from build_result().

    Returns:
        str: Path of the written CSV file.
    """
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    filename = f"ip_lookup_{timestamp}.csv"
    fieldnames = ["ip", "status", "country", "region", "city", "zip", "isp", "asn", "error"]

    with open(filename, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(results)

    logger.info("Results written to %s", filename)
    return filename


def main():
    """Main entry point: parse args, run lookups, write CSV."""
    args = parse_args()

    if args.file:
        targets = read_targets(args.file)
    else:
        targets = [args.ip]

    results = []
    for ip in targets:
        logger.info("Looking up: %s", ip)
        raw = query_ip(ip)
        result = build_result(raw)
        results.append(result)

        if result["status"] == "success":
            logger.info(
                "%s → %s, %s, %s | ISP: %s",
                result["ip"],
                result["city"],
                result["region"],
                result["country"],
                result["isp"],
            )
        else:
            logger.warning("Lookup failed for %s: %s", result["ip"], result["error"])

    write_results(results)


if __name__ == "__main__":
    main()
