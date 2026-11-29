import logging

from fastapi import FastAPI, HTTPException
from langchain_core.messages import HumanMessage, ToolMessage

from app import config
from app.graph import get_graph
from app.schemas import AskRequest, AskResponse

logger = logging.getLogger(__name__)

app = FastAPI()

@app.post("/ask")
def ask(data: AskRequest):
    try:
        result = get_graph().invoke(
            {"messages": [HumanMessage(content=data.question)]},
            {"recursion_limit": config.RECURSION_LIMIT},
        )
    except Exception:
        logger.exception("Agent run failed")
        raise HTTPException(
            status_code=502,
            detail="The agent failed to produce an answer. Is Ollama running?",
        )

    messages = result["messages"]
    return AskResponse(
        question=data.question,
        tools_used=[m.name for m in messages if isinstance(m, ToolMessage)],
        answer=messages[-1].content,
    )
