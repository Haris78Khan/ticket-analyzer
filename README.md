# AI-Powered Customer Feedback & Support Ticket Analyzer

A proof-of-concept pipeline that reads customer messages, filters out invalid ones, uses Gemini to extract structured data, and saves the results to CSV and SQLite.

## How it works

CSV input -> Ingestion -> Rule-based filter -> Gemini analysis -> Validator -> SQLite + CSV

1. **Ingestion (`ingest.py`)**: reads `data/tickets.csv`, trims text, removes empty rows and duplicates.
2. **Filter (`filters.py`)**: rejects spam/promotions, single-word greetings and greeting-only messages. No AI is used here, so it is free and fast. The reject reason is stored.
3. **AI analysis (`analyzer.py`)**: each valid message is sent to Gemini (`gemini-3.5-flash-lite`) and requests structured JSON: category, priority, sentiment, product and a suggested auto-reply.
4. **Validation (`validator.py`)**: checks all fields exist and use allowed values. Failed calls are retried (max 2), then marked `failed`.
5. **Storage (`storage.py`)**: writes `output/results.csv` and `output/tickets.db` (table `tickets`).

## Run

```bash
pip install -r requirements.txt
cp .env.example .env        # then put your GEMINI_API_KEY inside
python main.py              # real run
python main.py --mock       # offline test without API key (keyword-based, not AI)
```

Create a free Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey) and add it to `.env` as `GEMINI_API_KEY`. The free tier has usage limits that can change; see [Gemini API pricing](https://ai.google.dev/gemini-api/docs/pricing). Google may use free-tier prompts and responses to improve its products, so do not send sensitive customer data unless your privacy requirements allow it.

A summary (processed / ignored / failed and category counts) is printed at the end.

## Output columns

id, message, status (processed | ignored | failed), ignore_reason, category, priority, sentiment, product, auto_reply, processed_at

## Design notes

- Hybrid approach (rules + AI) keeps API cost low.
- Structured JSON output, validated before saving.
- Failures never crash the pipeline; they are logged and stored.
