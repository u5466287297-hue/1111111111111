# Forex Backend Bot

This is a simplified backend-only Forex Signals Bot for Render.

## How to deploy on Render:
1. Push this folder to a new GitHub repo.
2. Create a new **Web Service** in Render.
3. Set Python version to 3.9+.
4. **Start Command:**
```
uvicorn main:app --host 0.0.0.0 --port 10000
```
5. After deploy, check:
```
https://<your-service>.onrender.com/signals
```

## Endpoints:
- `/signals` → all signals
- `/signals/{symbol}` → signals for one symbol (EURUSD, GBPUSD, USDJPY, XAUUSD)
