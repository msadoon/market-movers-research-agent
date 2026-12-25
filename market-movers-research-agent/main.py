from enum import StrEnum
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx2

class Mover(BaseModel):
    symbol: str
    percent_changes: float
    change: float
    price: float

class MoverType(StrEnum):
    stocks = "stocks"
    crypto = "crypto"

class HTTPErrorDetail(StrEnum):
    timeout = "upstream connection timeout"
    request_error = "upstream error"

class TopstockAPI(StrEnum):
    base_url = "https://api.topstockdev.ca"
    movers = "/movers/"

app = FastAPI()

@app.get("/movers/{mover_type}")
async def movers(mover_type: MoverType):
    try:
        async with httpx2.AsyncClient(base_url = TopstockAPI.base_url) as client:
            if mover_type is MoverType.stocks:
                response = await client.get(TopstockAPI.movers + mover_type)
                print("status:", response.status_code)
                response.raise_for_status()
    except httpx2.TimeoutException:
        raise HTTPException(status_code=504, detail=HTTPErrorDetail.timeout)
    except httpx2.RequestError as exc:
        raise HTTPException(status_code=502, detail=HTTPErrorDetail.request_error)

    return response.json()