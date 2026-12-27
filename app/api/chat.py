
from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.agent import agent
from app.core.auth_dependency import get_current_user
from app.models.user import User

router = APIRouter(prefix="/genie", tags=["Genie"])


class ChatRequest(BaseModel):
    message: str


@router.post("/chat")
def chat(
    request: ChatRequest,
    current_user: User = Depends(get_current_user)
):
    config = {
        "configurable": {
            "thread_id": f"twiggy-user-{current_user.id}-v2"
        }
    }

    response = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": request.message
                }
            ]
        },
        config=config
    )

    return {
        "reply": response["messages"][-1].content
    }
