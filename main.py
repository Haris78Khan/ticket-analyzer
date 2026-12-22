"""Pipeline: CSV -> filter -> AI -> validate -> SQLite/CSV.

Usage:
    python main.py            # real run, needs GEMINI_API_KEY in .env
    python main.py --mock     # offline test without API
"""
import argparse
import logging
from datetime import datetime

from dotenv import load_dotenv

from analyzer import analyze_mock, analyze_with_gemini
from filters import check_message
from ingest import load_tickets
from storage import save
from validator import validate

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
log = logging.getLogger("pipeline")
MAX_RETRIES = 2


def analyze_with_retry(message, analyze_fn):
    last_err = None
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            return validate(analyze_fn(message))
        except Exception as e:  # API error, bad JSON, invalid values
            last_err = e
            log.warning("attempt %d failed: %s", attempt, e)
    raise RuntimeError(str(last_err))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mock", action="store_true", help="offline mode, no API")
    parser.add_argument("--input", default="data/tickets.csv")
    args = parser.parse_args()

    load_dotenv()
    analyze_fn = analyze_mock if args.mock else analyze_with_gemini
    df = load_tickets(args.input)
    rows = []

    for _, t in df.iterrows():
        now = datetime.now().isoformat(timespec="seconds")
        base = {"id": t["id"], "message": t["message"], "ignore_reason": "",
                "category": "", "priority": "", "sentiment": "",
                "product": "", "auto_reply": "", "processed_at": now}

        valid, reason = check_message(t["message"])
        if not valid:
            rows.append({**base, "status": "ignored", "ignore_reason": reason})
            log.info("Ticket %s ignored: %s", t["id"], reason)
            continue

        try:
            result = analyze_with_retry(t["message"], analyze_fn)
            rows.append({**base, **result, "status": "processed"})
            log.info("Ticket %s processed: %s / %s", t["id"], result["category"], result["priority"])
        except Exception as e:
            rows.append({**base, "status": "failed", "ignore_reason": str(e)})
            log.error("Ticket %s failed: %s", t["id"], e)

    out = save(rows, "output/tickets.db", "output/results.csv")
    print("\n=== SUMMARY ===")
    print(out["status"].value_counts().to_string())
    print("\nCategories:")
    print(out[out.status == "processed"]["category"].value_counts().to_string())


if __name__ == "__main__":
    main()
