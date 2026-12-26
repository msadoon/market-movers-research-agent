from enum import StrEnum
from typing import List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx2
import anthropic
import json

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

MODEL_NAME="claude-sonnet-5-6"
MAX_TOKENS_PER_REQUEST=1024
TOOLS = [{
    "name": "movers",
    "description": "Get todays's top movers. Use this when the user asks what is moving in the market. Ie. top gainers and losers.",
    "input_schema": {
        "type": "object", 
        "properties": {
            "mover_type": {
                "type": "string",
                "enum": ["stocks", "crypto"], 
            },
        },
        "required": ["mover_type"],
    },
}]
TOOL_CHOICE = {"type":"auto", 
               "disable_parallel_tool_use": True}

app = FastAPI()
client = anthropic.Anthropic()

@app.get("/ask/{question}")
async def ask(question: str) -> str:
    if len(question) <= 0:
        return
    else:
        messages = [{"role": "user", "content": question,}]
        response = __create_request(messages)
        tool_use = next(block for block in response.content if block.type == "tool_use")
        print(f"stop reason: {response.stop_reason}")
        mover_type_requested = tool_use.input["mover_type"]
        print(f"Claude called {tool_use.name} with {mover_type_requested}")

        if mover_type_requested != None:
            movers_result = await __movers(mover_type_requested)
        
        messages += [
            {"role": "assistant", "content": response.content},
            {
                "role": "user",
                "content": [
                    {
                        "type": "tool_result", 
                        "tool_use_id": tool_use.id, 
                        "content": json.dumps(movers_result),
                        }
                ],
            },
        ]

        followup = __create_request(messages)
        final_text = next(block for block in followup.content if block.type == "text")

        return final_text.text

# Internal
async def __movers(mover_type: MoverType):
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

def __create_request(messages: List) -> anthropic.Anthropic.Message:
    """
    Create anthropic client request from existing messages.
    """
    return client.messages.create(
                model=MODEL_NAME,
                max_tokens=MAX_TOKENS_PER_REQUEST,
                tools=TOOLS,
                tool_choice=TOOL_CHOICE,
                messages=messages,
            )
