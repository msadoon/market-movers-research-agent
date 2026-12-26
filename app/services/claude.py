import anthropic
import json
from typing import List
from ..services.topstock import movers

client = anthropic.AsyncAnthropic()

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

async def ask_claude(question: str) -> str:
    messages = [{"role": "user", "content": question,}]
    response = await __create_request(messages)
    tool_use = next(block for block in response.content if block.type == "tool_use")
    print(f"stop reason: {response.stop_reason}")
    mover_type_requested = tool_use.input["mover_type"]
    print(f"Claude called {tool_use.name} with {mover_type_requested}")

    if mover_type_requested != None:
        movers_result = await movers(mover_type_requested)
    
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

    followup = await __create_request(messages)
    final_text = next(block for block in followup.content if block.type == "text")

    return final_text.text

async def __create_request(messages: List) -> anthropic.Anthropic.Message:
    """
    Create anthropic client request from existing messages.
    """
    
    return await client.messages.create(
                model=MODEL_NAME,
                max_tokens=MAX_TOKENS_PER_REQUEST,
                tools=TOOLS,
                tool_choice=TOOL_CHOICE,
                messages=messages,
            )