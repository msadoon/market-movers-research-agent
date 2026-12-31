"""
import pytest
import httpx2
from ..schemas.topstock_schemas import MoverType
from ..services.claude import ClaudeService

class MockSuccess
class MockSuccessClaudeHTTPClient:
    async def get(self, url, **kwargs):
        return httpx2.Response(
            status_code=200,
            json={"losers": [{"symbol": "HOWL", "price": 0.9869, "percentChange": -93.63, "change": -14.52},
                             {"symbol": "RETO", "price": 0.128, "percentChange": -58.68, "change": -0.1818}],
                  "gainers": [{"symbol": "GGROW", "price": 0.0037, "percentChange": 184.62, "change": 0.0024},
                             {"symbol": "COOTW", "price": 0.0096, "percentChange": 113.33, "change": 0.0051}]},
            request=httpx2.Request("GET", url),
        )

class MockErrorMoversHTTPClient:
    async def get(self, url, **kwargs):
        return httpx2.Response(
            status_code=404,
            content="404: Not Found",
            request=httpx2.Request("GET", url),
        )

@pytest.mark.anyio
async def test_successful_movers():
    async_client = MockSuccessMoversHTTPClient()
    service = MoversService(http_client=async_client)
    result = await service.movers(MoverType.stocks)
    assert result["losers"][1]["symbol"] == "RETO"
    assert result["losers"][1]["change"] == -0.1818
    assert result["gainers"][0]["price"] == 0.0037

@pytest.mark.anyio
async def test_error_movers():
    async_client = MockErrorMoversHTTPClient()
    service = MoversService(http_client=async_client)
    try:
        _ = await service.movers(MoverType.stocks)
    except httpx2.HTTPStatusError as error:
        assert error.response.status_code == 404
"""