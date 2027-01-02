import pytest
from httpx2 import AsyncClient, MockTransport, Request, Response, HTTPStatusError
from app.schemas.topstock_schemas import MoverType
from app.services.topstock.movers import MoversService

_ERROR = "error"
_NO_ERROR = "no_error"
_ERROR_DATA = {"error": 404, "detail": "Not Found"}
_SAMPLE_DATA = {"losers": [{"symbol": "HOWL", "price": 0.9869, "percentChange": -93.63, "change": -14.52},
                            {"symbol": "RETO", "price": 0.128, "percentChange": -58.68, "change": -0.1818}],
                "gainers": [{"symbol": "GGROW", "price": 0.0037, "percentChange": 184.62, "change": 0.0024},
                            {"symbol": "COOTW", "price": 0.0096, "percentChange": 113.33, "change": 0.0051}]}

@pytest.fixture(scope="function", params=[_NO_ERROR, _ERROR])
async def responseHandler(request):
    url = MoversService.TopstockAPI.base_url + MoversService.TopstockAPI.movers
    status_code = 404
    json = _ERROR_DATA

    if request.param == _NO_ERROR:
        json = _SAMPLE_DATA
        status_code = 200

    response = Response(
        status_code=status_code,
        json=json,
        request=Request("GET", url),
    )

    def responseHandler(request: Request):
        return response

    yield responseHandler

@pytest.mark.anyio
async def test_movers(responseHandler):
    async with AsyncClient(
        base_url="", transport=MockTransport(responseHandler)
    
    ) as client:    
        service = MoversService(http_client=client)

        try:
            result = await service.movers(MoverType.stocks)
            
            assert result["losers"][1]["symbol"] == "RETO"
            assert result["losers"][1]["change"] == -0.1818
            assert result["gainers"][0]["price"] == 0.0037
        except HTTPStatusError as error:
            assert error.response.status_code == 404            