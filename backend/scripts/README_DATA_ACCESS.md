# Data Access & Management

This project supports both SQLite (dev fallback) and PostgreSQL (docker-compose). Below are the standard ways to run with Postgres and manage data.

## Run backend with Postgres (docker-compose)

1. Ensure `asyncpg` driver is installed in the backend image (requirements.txt already updated).
2. The `DATABASE_URL` is set to `postgresql+asyncpg://...` in `docker-compose.yml`.

Commands:

```powershell
# From repo root
docker compose build backend
docker compose up -d postgres adminer backend

# Verify API
Invoke-RestMethod -Uri "http://127.0.0.1:8000/health" | ConvertTo-Json -Depth 5
```

Adminer GUI:
- Open http://localhost:8080
- System: PostgreSQL
- Server: `postgres`
- Username: `finance_user`
- Password: `finance_password`
- Database: `family_finance`

## Change / Delete data via API (recommended)

Use API to keep business rules (like goal auto-progress) intact.

```powershell
$base = "http://127.0.0.1:8000/api/v1"
$token = "<JWT_TOKEN>"

# Update a transaction
$id = "<transaction_id>"
$body = @{ amount = 250000; goal_id = "<goal_uuid_or_empty>" } | ConvertTo-Json
Invoke-RestMethod -Method Put -Uri "$base/transactions/$id" -ContentType 'application/json' -Headers @{ Authorization = "Bearer $token" } -Body $body

# Delete a transaction
Invoke-RestMethod -Method Delete -Uri "$base/transactions/$id" -Headers @{ Authorization = "Bearer $token" }

# Update a goal
$gid = "<goal_id>"
$gbody = @{ current_amount = 1000000 } | ConvertTo-Json
Invoke-RestMethod -Method Put -Uri "$base/goals/$gid" -ContentType 'application/json' -Headers @{ Authorization = "Bearer $token" } -Body $gbody
```

## Inspect data directly in Postgres

CLI (psql):
```powershell
psql -h 127.0.0.1 -p 5432 -U finance_user -d family_finance
# password: finance_password
\dt
\d goals
\d transactions
SELECT t.id, t.type, t.amount, t.date, t.goal_id, g.goal_name
FROM transactions t
LEFT JOIN goals g ON g.id = t.goal_id
ORDER BY t.date DESC
LIMIT 20;
```

GUI (Adminer): Use the web UI to browse/edit rows.

## Migrating from SQLite to Postgres (optional)

For small datasets, export CSV from `backend/family_finance.db` and import via Adminer into Postgres tables with the same schema. Ensure UUID columns are valid UUID strings.

For an automated approach, consider a Python script that reads from SQLite and writes to Postgres using SQLAlchemy; reach out if you want this scripted.
