Suggested manual checks:
1. Register a new demo user.
2. Confirm the account starts with $10,000 virtual cash.
3. Buy a small notional amount of BTC-USD.
4. Confirm cash falls and a holding appears.
5. Sell part of that holding.
6. Try to sell more than held; the API should reject it.
7. Sign out and sign back in; demo activity should persist in SQLite.
8. Confirm /api/health reports DEMO_ONLY and live_trading false.
