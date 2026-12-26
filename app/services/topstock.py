import httpx2
from enum import StrEnum
from fastapi import HTTPException
from ..schemas.topstock_schemas import MoverType

class HTTPErrorDetail(StrEnum):
    timeout = "upstream connection timeout"
    request_error = "upstream error"

class TopstockAPI(StrEnum):
    base_url = "https://api.topstockdev.ca"
    movers = "/movers/"

async def movers(mover_type: MoverType):
    """
    Top market movers (gainers and losers) from api.topstockdev.ca/movers/
    """

    try:
        async with httpx2.AsyncClient(base_url = TopstockAPI.base_url) as client:
            response = await client.get(TopstockAPI.movers + mover_type)    
            response.raise_for_status()
                
    except httpx2.TimeoutException:
        raise HTTPException(status_code=504, detail=HTTPErrorDetail.timeout)
    except httpx2.RequestError as exc:
        raise HTTPException(status_code=502, detail=HTTPErrorDetail.request_error)

    return response.json()