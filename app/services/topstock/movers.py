import httpx2
from enum import StrEnum
from fastapi import HTTPException
from app.schemas.topstock_schemas import MoverType

class MoversService:
    _http_client: httpx2.AsyncClient

    def __init__(self, http_client: httpx2.AsyncClient) -> None:
        self._http_client = http_client

    class HTTPErrorDetail(StrEnum):
        timeout = "upstream connection timeout"
        request_error = "upstream error"

    class TopstockAPI(StrEnum):
        base_url = "https://api.topstockdev.ca"
        movers = "/movers/"

    async def movers(self, mover_type: MoverType):
        """
        Top market movers (gainers and losers) from api.topstockdev.ca/movers/
        """
        
        try:
            response = await self._http_client.get(mover_type)
            response.raise_for_status()
                    
        except httpx2.TimeoutException:
            raise HTTPException(status_code=504, detail=MoversService.HTTPErrorDetail.timeout)
        except httpx2.RequestError as exc:
            raise HTTPException(status_code=502, detail=MoversService.HTTPErrorDetail.request_error)

        return response.json()