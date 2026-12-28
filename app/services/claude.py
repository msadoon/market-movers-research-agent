import anthropic
import json
import httpx2
import logging
from typing import List
from enum import StrEnum
from ..services.topstock import movers, MoverType

client = anthropic.AsyncAnthropic()
log = logging.getLogger("app")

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
BOUNDARY_MESSAGE = "Only answer questions using the tool data and do not invent prices or tickers."

class ClientStopReason(StrEnum):
    end_turn = "end_turn"
    tool_use = "tool_use"

async def ask_claude(question: str) -> str:
    messages = [{"role": "user", "content": question,}]
    response = await __send_request(messages)

    if response.stop_reason == ClientStopReason.end_turn:
        final_text = next(block for block in response.content if block.type == "text")
        return final_text.text

    tool_use = next(block for block in response.content if block.type == ClientStopReason.tool_use)
    mover_type_requested = tool_use.input["mover_type"]
    log.info("stop_reason: %s", response.stop_reason)
    log.info("tool use: %s, parameter(s), %s", tool_use.name, mover_type_requested)

    if mover_type_requested != None:
        tool_result = await ask_topstock(mover_type_requested)

    messages += [
        {"role": "assistant", "content": response.content},
        {
            "role": "user",
            "content": [
                {
                    "type": "tool_result", 
                    "tool_use_id": tool_use.id, 
                    "content": tool_result,
                    }
            ],
        },
        {"role": "user", "content": BOUNDARY_MESSAGE}
    ]

    followup = await __send_request(messages)
    final_text = next(block for block in followup.content if block.type == "text")

    return final_text.text

async def ask_topstock(mover_type: MoverType) -> str:
    """
    Main tool call for market research. Can error.
    """
    try:
        movers_result = await movers(mover_type)
        return json.dumps(movers_result)
    except httpx2.HTTPStatusError as http_error:
        error_code = http_error.response.status_code
        error_detail = http_error.response.text
        return f"tool_error with code: {error_code} and description {error_detail}"


async def __send_request(messages: List) -> anthropic.Anthropic.Message:
    """
    Create anthropic client request from existing messages.
    """
    
    message = await client.messages.create(
                model=MODEL_NAME,
                max_tokens=MAX_TOKENS_PER_REQUEST,
                tools=TOOLS,
                tool_choice=TOOL_CHOICE,
                messages=messages,
            )

    log.info("Input tokens: %s", message.usage.input_tokens)
    log.info("Thinking tokens: %s", message.usage.output_tokens_details.thinking_tokens)
    log.info("Output tokens: %s", message.usage.output_tokens)
    log.info("Service tier: %s", message.usage.service_tier)
    log.info("Speed: %s", message.usage.speed)

    return message