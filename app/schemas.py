from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(..., min_length=1, max_length=2000)


class AskResponse(BaseModel):
    question: str
    tools_used: list[str] = Field(
        default_factory=list,
        description="Names of the tools the agent called, in order. Empty if it answered directly.",
    )
    answer: str
