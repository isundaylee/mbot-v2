# mbot-v2

## Architecture

Two AWS Lambda functions deployed from a single codebase:

- **mbot** (frontend) — Synchronous HTTP handler for webhooks. Routes requests via lambdarest.
  - Entry point: `lambda_function.py`
  - Routes: `/relay`, `/alertmanager`, `/webhook` (Facebook), `/slack`, `/metrics`
  - The `/slack` handler verifies the request signature then asynchronously invokes the backend Lambda via boto3.

- **mbot_backend** (backend) — Asynchronous event processor for Slack messages.
  - Entry point: `lambda_function_backend.py`
  - Processes Slack events through the Bot framework and its features (e.g. GoogleAppsRecorderFeature).

Both Lambda functions share the `mbot/` package.

## Key directories

- `mbot/handlers/` — Route handlers (slack, bot/facebook, relay, alertmanager, metrics)
- `mbot/bot/` — Bot framework: feature-based message processing, action kits
- `mbot/bot/features/` — Bot features (e.g. GoogleAppsRecorderFeature for health data recording)
- `mbot/utils/` — Clients and helpers (Google Sheets, Facebook Messenger, Slack formatting)
- `dist/` — Build artifacts (gitignored)

## Build & deploy

Managed via `makefile`. Requires AWS CLI credentials configured locally.

```
make dist/mbot.zip          # Build frontend package
make dist/mbot_backend.zip  # Build backend package
make deploy_frontend         # Deploy frontend Lambda to us-east-1
make deploy_backend          # Deploy backend Lambda to us-east-1
make deploy                  # Deploy both
make clean                   # Remove build artifacts
```

Build packages Python dependencies from `requirements.txt` into `dist/packages/`, then zips them with the Lambda entry point and `mbot/` directory.

There is no CI/CD pipeline — deployment is manual.

## External integrations

- Facebook Messenger (Graph API v2.6)
- Slack (Events API with signature verification)
- Google Sheets API v4 (health data storage)
- Prometheus AlertManager (alert webhooks)
- Prometheus metrics exposition (`/metrics`)

## Runtime

- Python 3.10.3 (see `.python-version`)
- AWS Lambda, us-east-1
- Dependencies bundled in zip (no Lambda layers)
