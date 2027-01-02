import anthropic
import json
import httpx2
import logging
from typing import List
from enum import StrEnum
from app.services.topstock.movers import MoversService, MoverType

class AnthropicService:
    class ClientStopReason(StrEnum):
            end_turn = "end_turn"
            tool_use = "tool_use"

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

    _log = logging.getLogger("app")
    _claude_client: anthropic.AsyncAnthropic
    _tool_service: MoversService

    def __init__(self, claude_client: anthropic.AsyncAnthropic, tool_service: MoversService) -> None:
       self._claude_client = claude_client
       self._tool_service = tool_service

    async def ask_claude(self, question: str) -> str:
        messages = [{"role": "user", "content": question,}]
        response = await self.__send_request(messages)

        if response.stop_reason == AnthropicService.ClientStopReason.end_turn:
            final_text = next(block for block in response.content if block.type == "text")
            return final_text.text

        tool_use = next(block for block in response.content if block.type == AnthropicService.ClientStopReason.tool_use)
        mover_type_requested = tool_use.input["mover_type"]
        if self._log.isEnabledFor(logging.INFO):
            self._log.info("stop_reason: %s", response.stop_reason)
            self._log.info("tool use: %s, parameter(s), %s", tool_use.name, mover_type_requested)

        if mover_type_requested != None:
            tool_result = await self.__ask_tool_service(mover_type_requested)
   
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
            {"role": "user", "content": self.BOUNDARY_MESSAGE}
        ]

        followup = await self.__send_request(messages)
        final_text = next(block for block in followup.content if block.type == "text")

        return final_text.text

    async def __ask_tool_service(self, mover_type: MoverType) -> str:
        """
        Main tool call for market research. Can error.
        """
        try:
            movers_result = await self._tool_service.movers(mover_type)
            return json.dumps(movers_result)
        except httpx2.HTTPStatusError as http_error:
            error_code = http_error.response.status_code
            error_detail = http_error.response.text
            return f"tool_error with code: {error_code} and description {error_detail}"


    async def __send_request(self, messages: List) -> anthropic.Anthropic.Message:
        """
        Create anthropic client request from existing messages.
        """
        
        message = await self._claude_client.messages.create(
                    model=self.MODEL_NAME,
                    max_tokens=self.MAX_TOKENS_PER_REQUEST,
                    tools=self.TOOLS,
                    tool_choice=self.TOOL_CHOICE,
                    messages=messages,
                )
        
        if self._log.isEnabledFor(logging.INFO):
            self._log.info("Input tokens: %s", message.usage.input_tokens)
            self._log.info("Thinking tokens: %s", message.usage.output_tokens_details.thinking_tokens)
            self._log.info("Output tokens: %s", message.usage.output_tokens)
            self._log.info("Service tier: %s", message.usage.service_tier)
            self._log.info("Speed: %s", message.usage.speed)

        return message