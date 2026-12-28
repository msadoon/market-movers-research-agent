from typing import Annotated
from fastapi import APIRouter, Body, Depends
from .deps import get_claude_service
from ..schemas.research_schemas import AskRequest, AskResponse
from ..services.claude import ClaudeService

router = APIRouter()

@router.post("/ask", response_model=AskResponse)
async def ask(req: Annotated[AskRequest, Body()], service: ClaudeService = Depends(get_claude_service)):
    claudes_answer = await service.ask_claude(req.question)
    
    return {"answer": claudes_answer}