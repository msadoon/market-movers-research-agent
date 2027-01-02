class MockAnthropicService:
    async def ask_claude(self, question: str) -> str:
        return "test_answer"
    