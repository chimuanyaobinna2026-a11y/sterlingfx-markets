from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.orm import Session
from sqlalchemy import select, func
from .database import get_db
from .models import User, Holding, Order
from .schemas import RegisterIn, LoginIn, OrderIn
from .security import hash_password, verify_password, create_access_token, decode_access_token
import os
import httpx
from dotenv import load_dotenv
load_dotenv()
COINGECKO_API_KEY = os.getenv("COINGECKO_API_KEY")
router = APIRouter(prefix="/api")

# Illustrative demo prices only. Never use these as live execution prices.
MARKETS = [
    {"symbol":"BTC-USD","name":"Bitcoin","category":"Crypto","price":67420.50,"change":2.41},
    {"symbol":"ETH-USD","name":"Ethereum","category":"Crypto","price":3520.80,"change":1.82},
    {"symbol":"SOL-USD","name":"Solana","category":"Crypto","price":148.25,"change":-0.74},
    {"symbol":"EURUSD","name":"Euro / US Dollar","category":"Forex","price":1.0842,"change":0.18},
    {"symbol":"GBPUSD","name":"British Pound / US Dollar","category":"Forex","price":1.2715,"change":-0.12},
    {"symbol":"XAUUSD","name":"Gold","category":"Commodities","price":2168.30,"change":0.63},
    {"symbol":"AAPL","name":"Apple","category":"Stocks","price":189.84,"change":0.91},
    {"symbol":"NVDA","name":"NVIDIA","category":"Stocks","price":875.28,"change":1.37},
]


def current_user(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Please sign in.")
    user_id = decode_access_token(authorization[7:])
    user = db.get(User, user_id) if user_id else None
    if not user:
        raise HTTPException(status_code=401, detail="Session expired. Please sign in again.")
    return user

@router.post("/auth/register")
def register(data: RegisterIn, db: Session = Depends(get_db)):
    email = data.email.lower()
    if db.scalar(select(User).where(User.email == email)):
        raise HTTPException(status_code=409, detail="An account with this email already exists.")
    user = User(name=data.name.strip(), email=email, password_hash=hash_password(data.password), cash_balance=10000.0)
    db.add(user); db.commit(); db.refresh(user)
    return {"token": create_access_token(user.id), "user": {"id":user.id,"name":user.name,"email":user.email,"role":user.role,"cash_balance":user.cash_balance}}

@router.post("/auth/login")
def login(data: LoginIn, db: Session = Depends(get_db)):
    user = db.scalar(select(User).where(User.email == data.email.lower()))
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Email or password is incorrect.")
    return {"token": create_access_token(user.id), "user": {"id":user.id,"name":user.name,"email":user.email,"role":user.role,"cash_balance":user.cash_balance}}

@router.get("/me")
def me(user: User = Depends(current_user)):
    return {"id":user.id,"name":user.name,"email":user.email,"role":user.role,"cash_balance":user.cash_balance}

@router.get("/markets")
async def markets():
    url = "https://api.coingecko.com/api/v3/simple/price"

    params = {
        "ids": "bitcoin,ethereum,solana",
        "vs_currencies": "usd",
        "include_24hr_change": "true",
        "include_last_updated_at": "true"
    }

    headers = {
        "x-cg-demo-api-key": COINGECKO_API_KEY
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(
            url,
            params=params,
            headers=headers
        )
        response.raise_for_status()
        prices = response.json()

    coin_ids = {
        "BTC-USD": "bitcoin",
        "ETH-USD": "ethereum",
        "SOL-USD": "solana"
    }

    updated_markets = []

    for market in MARKETS:
        item = market.copy()
        coin_id = coin_ids.get(item["symbol"])

        if coin_id and coin_id in prices:
            item["price"] = prices[coin_id]["usd"]
            item["change"] = prices[coin_id].get(
                "usd_24h_change", item["change"]
            )
            item["source"] = "CoinGecko"

        updated_markets.append(item)

    return {
        "mode": "LIVE_CRYPTO_MARKET_DATA",
        "markets": updated_markets,
        "last_updated": prices["bitcoin"].get("last_updated_at")
    }

@router.get("/portfolio")
def portfolio(user: User = Depends(current_user), db: Session = Depends(get_db)):
    holdings = db.scalars(select(Holding).where(Holding.user_id == user.id, Holding.quantity > 0)).all()
    market_map = {m["symbol"]:m for m in MARKETS}
    positions=[]
    market_value=0.0
    for h in holdings:
        m=market_map.get(h.symbol)
        if not m: continue
        value=h.quantity*m["price"]; market_value += value
        positions.append({"symbol":h.symbol,"name":m["name"],"quantity":h.quantity,"avg_entry":h.avg_entry,"demo_price":m["price"],"market_value":value})
    return {"cash_balance":user.cash_balance,"positions":positions,"market_value":market_value,"total_equity":user.cash_balance+market_value}

@router.post("/orders")
def place_order(data: OrderIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    symbol=data.symbol.upper()
    side=data.side.upper()
    market=next((m for m in MARKETS if m["symbol"]==symbol),None)
    if not market: raise HTTPException(status_code=400, detail="That market is not in this demo.")
    if side not in ("BUY","SELL"): raise HTTPException(status_code=400, detail="Side must be BUY or SELL.")
    price=market["price"]
    quantity=data.notional/price
    holding=db.scalar(select(Holding).where(Holding.user_id==user.id, Holding.symbol==symbol))
    if side=="BUY":
        if data.notional > user.cash_balance: raise HTTPException(status_code=400, detail="Insufficient demo cash balance.")
        user.cash_balance -= data.notional
        if not holding:
            holding=Holding(user_id=user.id,symbol=symbol,quantity=0.0,avg_entry=price); db.add(holding)
        new_qty=holding.quantity+quantity
        holding.avg_entry=((holding.quantity*holding.avg_entry)+(quantity*price))/new_qty
        holding.quantity=new_qty
    else:
        if not holding or holding.quantity + 1e-12 < quantity:
            raise HTTPException(status_code=400, detail="You do not hold enough of this asset in your demo portfolio.")
        holding.quantity-=quantity
        user.cash_balance += data.notional
    order=Order(user_id=user.id,symbol=symbol,side=side,quantity=quantity,price=price,notional=data.notional,status="SIMULATED")
    db.add(order); db.commit(); db.refresh(order)
    return {"message":f"Demo {side.lower()} order simulated.","order":{"id":order.id,"symbol":symbol,"side":side,"quantity":quantity,"price":price,"notional":data.notional,"status":"SIMULATED"},"cash_balance":user.cash_balance}

@router.get("/activity")
def activity(user: User = Depends(current_user), db: Session = Depends(get_db)):
    orders=db.scalars(select(Order).where(Order.user_id==user.id).order_by(Order.created_at.desc()).limit(100)).all()
    return {"orders":[{"id":o.id,"symbol":o.symbol,"side":o.side,"quantity":o.quantity,"price":o.price,"notional":o.notional,"status":o.status,"created_at":o.created_at.isoformat()} for o in orders]}

@router.get("/admin/summary")
def admin_summary(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if user.role != "admin": raise HTTPException(status_code=403, detail="Admin access required.")
    return {"users":db.scalar(select(func.count(User.id))) or 0,"demo_orders":db.scalar(select(func.count(Order.id))) or 0,"notice":"Demo-only operational summary. No real funds are held."}
