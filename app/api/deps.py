from app.services.topstock.movers import MoversService
from app.services.anthropic.anthropic import AnthropicService
from httpx2 import AsyncClient
from fastapi import Depends
from typing import Annotated
import anthropic

def movers_api_url() -> str:
    return MoversService.TopstockAPI.base_url + MoversService.TopstockAPI.movers

async def anthropic_client():
    async with anthropic.AsyncAnthropic() as client:
        yield client

async def movers_client(base_url: Annotated[str, Depends(movers_api_url, scope="lifespan")]):
    async with AsyncClient(base_url=base_url) as client:
        yield client

ToolClientDependency = Annotated[AsyncClient, Depends(movers_client, scope="lifespan")]
AnthropicClientDependency = Annotated[anthropic.AsyncAnthropic, Depends(anthropic_client, scope="lifespan")]

async def tool_service(tool_client: ToolClientDependency) -> MoversService:
    return MoversService(tool_client)

ToolServiceDependency = Annotated[MoversService, Depends(tool_service, scope="lifespan")]

async def anthropic_service(anthropic_client: AnthropicClientDependency, tool_service: ToolServiceDependency):
    return AnthropicService(claude_client=anthropic_client, tool_service=tool_service)

AnthropicServiceDependency = Annotated[AnthropicService, Depends(anthropic_service, scope="lifespan")]

async def get_anthropic_service(anthropic_service: AnthropicServiceDependency) -> AnthropicService:
    return anthropic_service