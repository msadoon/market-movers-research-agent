from typing import Annotated
from fastapi import APIRouter, Body
from ..schemas.research_schemas import AskRequest, AskResponse
from ..services.claude import ask_claude

router = APIRouter()

@router.post("/ask", response_model=AskResponse)
async def ask(req: Annotated[AskRequest, Body()]):
    claudes_answer = await ask_claude(req.question)
    
    return {"answer": claudes_answer}