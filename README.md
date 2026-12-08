# SterlingFx Markets — Full-stack demo platform

A local educational prototype containing a responsive trading website, FastAPI backend, SQLite database, account registration/login, demo balances, simulated buy/sell orders, portfolio and activity history, and a basic admin overview.

## Important: what this is (and is not)
This is **not a licensed brokerage, exchange, investment adviser, custodian, payment processor, or live trading system**. All listed prices are clearly labelled illustrative sample prices. All funds are virtual demo credits. No real deposits, withdrawals, crypto transfers, live orders, or investment returns are processed or promised.

Do not collect customer money, identity documents, or real credentials with this prototype. Before any real-money service is considered, obtain jurisdiction-specific legal/compliance advice and required licences/registrations; engage authorised execution, custody and payment providers; complete KYC/AML and sanctions controls; and arrange security, privacy, audit, consumer-protection and operational reviews.

## Requirements
- Python 3.10+
- VS Code (or another editor)
- A modern browser

## Run on Windows
1. Extract this ZIP.
2. Open the `SterlingFx-Markets-Full` folder in VS Code.
3. In VS Code choose **Terminal → New Terminal**.
4. Run:

```powershell
cd backend
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
py -m uvicorn app.main:app --reload
```

If PowerShell blocks activation, run this once in that terminal:
`Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
Then activate the environment again.

5. Open `http://127.0.0.1:8000` in your browser.
6. API documentation: `http://127.0.0.1:8000/docs`

## Run on macOS/Linux
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

## First use
- Choose **Create demo account** and register.
- Each new account starts with **$10,000 virtual demo credits**.
- Select an asset, choose Buy or Sell, enter a USD notional amount and submit.
- Selling is limited to assets already held in the demo portfolio.
- Positions, orders and activity are stored in the local SQLite database.

## Admin overview
The admin endpoint is protected by a role check. New accounts are regular users. To grant admin access for local testing only, open the SQLite database with a SQLite viewer and change that account's `role` field to `admin`. Do not expose this development database or admin function publicly.

## Project structure
```text
SterlingFx-Markets-Full/
├── frontend/
│   ├── index.html
│   ├── css/style.css
│   └── js/app.js
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── database.py
│   │   ├── models.py
│   │   ├── schemas.py
│   │   ├── security.py
│   │   └── routes.py
│   ├── scripts/
│   ├── requirements.txt
│   └── .env.example
├── tests/
└── README.md
```

## Prototype limitations
- Market prices are static sample data, not live or delayed exchange feeds.
- Demo execution is a simplified notional model; it omits spreads, fees, slippage, leverage, margin, corporate actions and market hours.
- SQLite is for local development only.
- JWT secret and CORS settings must be changed and hardened before deployment.
- This project has not undergone a security audit or regulatory review.
