from enum import StrEnum
from fastapi import FastAPI

class MoverType(StrEnum):
    stocks = "stocks"
    crypto = "crypto"

app = FastAPI()

@app.get("/movers/{mover_type}")
async def movers(mover_type: MoverType):
    params = "unavailable"
     
    if mover_type is MoverType.stocks:
        params = mover_type.value

    return params
