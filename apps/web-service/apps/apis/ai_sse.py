from typing import Annotated
from apps.exception.base import BusinessException
from sqlalchemy.ext.asyncio import AsyncSession
from apps.models.user import User
from fastapi import APIRouter, Depends, Request
from starlette.responses import StreamingResponse

from apps.cores.auth import get_current_user, security_scheme
from apps.cores.config import common_settings
from apps.cores.database import get_db, get_session_factory
from apps.cores.logger.log_record import LogRecord
from apps.schemas.ai import AiSendMessageRequest
from apps.service.ai_service import AiService

router = APIRouter(prefix="/api/ai/sse", tags=["AI SSE"])


def _log_unexpected_stream_error(
    action: str,
    *,
    user_id: int,
    product_id: int,
    exc: Exception,
) -> None:
    LogRecord(
        message=(
            f"AI SSE {action}失败: user_id={user_id}, product_id={product_id}, "
            f"exception={type(exc).__name__}: {exc}"
        )
    ).error(exc=exc)


def _unexpected_stream_error_message(exc: Exception) -> str:
    if common_settings.environment == "production":
        return "未知异常"

    # SSE data lines must stay single-line; keep the traceback in server logs.
    detail = f"{type(exc).__name__}: {exc}".replace("\r", " ").replace("\n", " ")
    return f"AI请求失败: {detail}"


@router.get("/initialize/{product_id}")
async def initialize_conversation(
    request: Request,
    product_id: int,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    request.state.is_stream = True
    svc = AiService(db)

    async def event_stream():
        try:
            async for chunk in svc.initialize(user.id, product_id):
                yield f"data: {chunk}\n\n"
        except BusinessException as e:
            yield f"event: error\ndata: {e.message}\n\n"
        except Exception as e:
            _log_unexpected_stream_error(
                "初始化对话",
                user_id=user.id,
                product_id=product_id,
                exc=e,
            )
            yield f"event: error\ndata: {_unexpected_stream_error_message(e)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")


@router.post("/message")
async def send_message(
    request: Request,
    data: AiSendMessageRequest,
    user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    request.state.is_stream = True
    svc = AiService(db)

    async def event_stream():
        try:
            async for chunk in svc.send_message_stream(
                user.id, data.product_id, data.content
            ):
                yield f"data: {chunk}\n\n"
        except BusinessException as e:
            yield f"event: error\ndata: {e.message}\n\n"
        except Exception as e:
            _log_unexpected_stream_error(
                "发送消息",
                user_id=user.id,
                product_id=data.product_id,
                exc=e,
            )
            yield f"event: error\ndata: {_unexpected_stream_error_message(e)}\n\n"

    return StreamingResponse(event_stream(), media_type="text/event-stream")
