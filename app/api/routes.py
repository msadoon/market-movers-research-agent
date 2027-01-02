from typing import Annotated
from fastapi import APIRouter, Body, Depends
from app.api.deps import get_anthropic_service
from app.schemas.research_schemas import AskRequest, AskResponse
from app.services.anthropic.anthropic import AnthropicService

router = APIRouter()

@router.post("/ask", response_model=AskResponse)
async def ask(req: Annotated[AskRequest, Body()], service: AnthropicService = Depends(get_anthropic_service)):
    claudes_answer = await service.ask_claude(req.question)
    
    return {"answer": claudes_answer}