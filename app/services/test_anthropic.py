# TODO: testing asking claude - no tool use
# TODO: asking claude - tool use, tool error
import pytest
from ..services.mock_anthropic_client import MockAsyncAnthropicClient, MockContentBlock, MockMessage, MockMessages
from ..services.mock_movers import MockMoversService
from ..services.anthropic import AnthropicService

_expected_final_answer = "final_text"
_mockToolUseContentBlock = MockContentBlock(id=1, type="tool_use", text="some text", input={"mover_type":"crypto"})
_mockEndTurnContentBlock = MockContentBlock(id=2, type="text", text=_expected_final_answer)
_mockMessage = MockMessage(stop_reason="tool_use", content=[_mockToolUseContentBlock, _mockEndTurnContentBlock])
_mockMessages = MockMessages(message=_mockMessage)
_mockAsyncAnthropicClient = MockAsyncAnthropicClient(messages=_mockMessages)
_sampleData = {"losers": [{"symbol": "HOWL", "price": 0.9869, "percentChange": -93.63, "change": -14.52},
                          {"symbol": "RETO", "price": 0.128, "percentChange": -58.68, "change": -0.1818}],
               "gainers": [{"symbol": "GGROW", "price": 0.0037, "percentChange": 184.62, "change": 0.0024},
                           {"symbol": "COOTW", "price": 0.0096, "percentChange": 113.33, "change": 0.0051}]}
_mockToolService = MockMoversService(data=_sampleData, error=False)

@pytest.mark.anyio
async def test_ask_claude_with_tool_use():
    _service = AnthropicService(claude_client=_mockAsyncAnthropicClient, tool_service=_mockToolService)

    response = await _service.ask_claude(question="test_question")
    assert response == _expected_final_answer
