import json

from fastapi import Request
from fastapi.responses import JSONResponse


async def unified_response(request: Request, call_next):
    response = await call_next(request)

    if not request.url.path.startswith("/api/") or getattr(
        request.state, "exception_handled", False
    ):
        return response

    body = b""
    async for chunk in response.body_iterator:
        body += chunk

    headers = dict(response.headers)
    headers.pop("content-length", None)

    data = json.loads(body) if body else None
    if response.status_code >= 400:
        return JSONResponse(
            content=data,
            status_code=response.status_code,
            headers=headers,
        )

    return JSONResponse(
        content={"code": "200", "data": data, "message": "success"},
        status_code=response.status_code,
        headers=headers,
    )


MIDDLEWARE = (unified_response, {})
