from typing import List, Dict
import copy

class MockContentBlock:
    type: str
    text: str
    id: int
    input: Dict[str, object]

    def __init__(self, id: int, type: str, text: str, input: Dict[str, object] | None = None):
        self.id = id
        self.type = type
        self.text = text
        self.input = input

class MockMessage:
    stop_reason: str
    content: List[MockContentBlock]

    def __init__(self, stop_reason: str, content: List[MockContentBlock]):
        self.stop_reason = stop_reason
        self.content = content

class MockMessages:
    _sampleMessage: MockMessage        

    def __init__(self, message: MockMessage):
        self._sampleMessage = message
    
    async def create(self, **kwargs) -> MockMessage:
        message_copy = copy.deepcopy(self._sampleMessage)
        # Remove content blocks as they are used up.
        self._sampleMessage.content.pop(0)
        
        return message_copy

class MockAsyncAnthropicClient:
    messages = MockMessages

    def __init__(self, messages: MockMessages):
          self.messages = messages
