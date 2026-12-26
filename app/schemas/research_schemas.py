from pydantic import BaseModel, Field

class AskRequest(BaseModel):
    question: str = Field(min_length=1, description="A user created question around daily top movers.")

class AskResponse(BaseModel):
    answer: str = Field(min_length=1, description="Agentic response to user ask request.")
