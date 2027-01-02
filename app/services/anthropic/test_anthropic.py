import pytest
from fastapi import HTTPException
from app.services.anthropic.mock_anthropic_client import MockAsyncAnthropicClient, MockContentBlock, MockMessage, MockMessages
from app.services.topstock.mock_movers import MockMoversService
from app.services.anthropic.anthropic import AnthropicService

_EXPECTED_FINAL_ANSWER = "final_text"
_EXPECTED_ERROR = "expected_error"
_END_TURN = "end_turn"
_TOOL_USE = "tool_use"
_TOOL_ERROR = "tool_error"
_NO_TOOL_ERROR = "no_tool_error"
_SAMPLE_DATA = {"losers": [{"symbol": "HOWL", "price": 0.9869, "percentChange": -93.63, "change": -14.52},
                            {"symbol": "RETO", "price": 0.128, "percentChange": -58.68, "change": -0.1818}],
                "gainers": [{"symbol": "GGROW", "price": 0.0037, "percentChange": 184.62, "change": 0.0024},
                            {"symbol": "COOTW", "price": 0.0096, "percentChange": 113.33, "change": 0.0051}]}

@pytest.fixture(scope="function", params=[_TOOL_ERROR, _NO_TOOL_ERROR])
def base_service(request):
    
    tool_error = False
    
    if request.param == _TOOL_ERROR:
        tool_error = True
    
    _mockToolService = MockMoversService(data=_SAMPLE_DATA, error=tool_error)
    
    return _mockToolService

@pytest.fixture(scope="function", params=[_END_TURN, _TOOL_USE])
def base_client(request):
    stop_reason = request.param
    _mockNoToolUseContentBlock = MockContentBlock(id=1, type="text", text=_EXPECTED_FINAL_ANSWER, input={"mover_type":"crypto"}) 
    content = [_mockNoToolUseContentBlock]
    
    if stop_reason == _TOOL_USE:
        _mockEndTurnContentBlock = MockContentBlock(id=2, type="tool_use", text="some text", input={"mover_type":"crypto"})
        content.insert(0, _mockEndTurnContentBlock)
        
    _mockMessage = MockMessage(stop_reason=stop_reason, content=content)
    _mockMessages = MockMessages(message=_mockMessage)
    _mockAsyncAnthropicClient = MockAsyncAnthropicClient(messages=_mockMessages)

    yield _mockAsyncAnthropicClient

@pytest.mark.anyio
async def test_ask_claude(base_client, base_service):
    _service = AnthropicService(claude_client=base_client, tool_service=base_service)

    try:
        response = await _service.ask_claude(question="test_question")
    
        assert response == _EXPECTED_FINAL_ANSWER
    except HTTPException as error:
        assert error.status_code == 404
        assert error.detail == _EXPECTED_ERROR
