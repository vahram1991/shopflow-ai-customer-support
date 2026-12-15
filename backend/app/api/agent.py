
import logging
from typing import Dict, Any

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.core.config import settings
from app.core.dependencies import get_current_customer

from app.agents.tool_setup import build_tool_registry
from app.agents.tool_loop import run_agent_loop
from app.agents.mock_agent import mock_agent_step
from app.agents.claude_agent import run_claude_agent


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/agent",
    tags=["Agent"],
)


class AgentChatRequest(BaseModel):
    message: str = Field(
        min_length=1,
        max_length=2000,
    )


@router.post("/chat")
def chat_with_agent(
    payload: AgentChatRequest,
    db: Session = Depends(get_db),
    current_customer=Depends(get_current_customer),
) -> Dict[str, Any]:

    registry = build_tool_registry(
        db=db,
        customer_id=current_customer.id,
    )

    provider = settings.LLM_PROVIDER.strip().lower()

    if provider == "mock":
        result = run_agent_loop(
            registry=registry,
            agent_step=mock_agent_step,
            user_message=payload.message,
        )

    elif provider == "claude":
        try:
            result = run_claude_agent(
                registry=registry,
                user_message=payload.message,
            )

        except RuntimeError as error:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail=str(error),
            )

        except Exception:
            logger.exception("Claude Agent request failed.")

            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="AI provider is currently unavailable. Please try again.",
            )

    else:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Invalid LLM_PROVIDER configuration.",
        )

    return {
        "message": payload.message,
        "provider": provider,
        **result,
    }
