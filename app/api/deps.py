from ..services.movers import MoversService
from ..services.claude import ClaudeService
import httpx2

_async_http_client = httpx2.AsyncClient()

def get_claude_service() -> ClaudeService:
    return ClaudeService(_async_http_client)

def get_movers_service() -> MoversService:
    return MoversService(_async_http_client)