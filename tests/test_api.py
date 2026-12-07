from fastapi.testclient import TestClient
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage

from app.main import app

client = TestClient(app)


class FakeGraph:
    def __init__(self, messages):
        self._messages = messages

    async def ainvoke(self, *_args, **_kwargs):
        return {"messages": self._messages}


def test_ask_direct_answer(monkeypatch):
    fake = FakeGraph([HumanMessage(content="2+2?"), AIMessage(content="4")])
    monkeypatch.setattr("app.main.get_graph", lambda: fake)

    response = client.post("/", json={"question": "2+2?"})

    assert response.status_code == 200
    assert response.json() == {"question": "2+2?", "tools_used": [], "answer": "4"}


def test_ask_reports_tools_used(monkeypatch):
    fake = FakeGraph(
        [
            HumanMessage(content="Any unread emails?"),
            AIMessage(
                content="",
                tool_calls=[{"name": "read_gmail", "args": {}, "id": "1"}],
            ),
            ToolMessage(content="[]", tool_call_id="1", name="read_gmail"),
            AIMessage(content="No unread emails."),
        ]
    )
    monkeypatch.setattr("app.main.get_graph", lambda: fake)

    response = client.post("/", json={"question": "Any unread emails?"})

    assert response.status_code == 200
    assert response.json()["tools_used"] == ["read_gmail"]
    assert response.json()["answer"] == "No unread emails."


def test_ask_rejects_empty_question():
    assert client.post("/", json={"question": ""}).status_code == 422


def test_ask_returns_502_when_agent_fails(monkeypatch):
    class Broken:
        def ainvoke(self, *_a, **_k):
            raise ConnectionError("ollama down")

    monkeypatch.setattr("app.main.get_graph", lambda: Broken())

    assert client.post("/", json={"question": "hi"}).status_code == 502
