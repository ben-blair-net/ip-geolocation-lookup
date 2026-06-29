# IP Geolocation Lookup Tool

A command-line Python tool that queries the [ip-api.com](http://ip-api.com) REST API for geolocation and ISP data on one or more IP addresses. Supports single lookups and bulk file input. Results are logged to a timestamped CSV file.

---

## Features

- Single IP lookup via positional argument
- Bulk lookup from a plain-text file (`targets.txt`), one IP per line
- Returns country, region, city, ZIP, ISP, and ASN data
- Logs results to a timestamped CSV (`ip_lookup_YYYYMMDD_HHMMSS.csv`)
- stdlib only — no third-party dependencies
- PEP 8 compliant, fully docstrung, Python 3.12-safe

---

## Requirements

- Python 3.8+
- No external packages required

---

## Usage

**Single IP lookup:**
```bash
python ip_lookup.py 8.8.8.8
```

**Bulk lookup from file:**
```bash
python ip_lookup.py --file targets.txt
```

---

## Input Format (`targets.txt`)

One IP address per line. Blank lines are ignored.

```
8.8.8.8
1.1.1.1
208.67.222.222
```

---

## Output

A timestamped CSV is written to the current directory:

```
ip_lookup_20250615_143022.csv
```

| ip | status | country | region | city | zip | isp | asn | error |
|----|--------|---------|--------|------|-----|-----|-----|-------|
| 8.8.8.8 | success | United States | California | Mountain View | 94043 | Google LLC | AS15169 Google LLC | |
| 1.1.1.1 | success | Australia | Queensland | South Brisbane | 4101 | Cloudflare | AS13335 Cloudflare | |

---

## Project Structure

```
ip-geolocation-lookup/
├── ip_lookup.py     # Main script
├── targets.txt      # Sample bulk input file
└── README.md        # This file
```

---

## Notes

- ip-api.com free tier allows 45 requests per minute. For large bulk jobs, add a `time.sleep(1.5)` between requests.
- The API does not require an API key for basic fields.
- This tool uses `urllib.request` from the Python stdlib — no `requests` library needed.

---

## Author

Ben Blair — [github.com/ben-blair-net](https://github.com/ben-blair-net) | [linkedin.com/in/ben-blair-net](https://www.linkedin.com/in/ben-blair-net)
