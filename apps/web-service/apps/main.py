from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException
from apps.cores.middleware import register_middleware
from apps.cores.config import common_settings, web_settings
from apps.exception import BusinessException
from apps.exception.handler.docs import generate_error_docs
from apps.exception.handler.handlers import exception_handler
from apps.cores.openapi import setup_openapi

app = FastAPI(
    title=web_settings.app_name,
    description=generate_error_docs(),
    docs_url=None if common_settings.environment == "production" else "/docs",
    redoc_url=None if common_settings.environment == "production" else "/redoc",
    openapi_url=(
        None if common_settings.environment == "production" else "/openapi.json"
    ),
)


# 注册中间件
register_middleware(app)

# 调整接口文档schema格式
setup_openapi(app)

# 注册全局异常处理器（覆盖 Starlette/FastAPI 内置处理器 + 兜底未知异常）
app.add_exception_handler(RequestValidationError, exception_handler)
app.add_exception_handler(HTTPException, exception_handler)
app.add_exception_handler(BusinessException, exception_handler)
app.add_exception_handler(Exception, exception_handler)


# 注册路由
from apps.apis.products import router as product_router
from apps.apis.categories import router as category_router
from apps.apis.skus import router as sku_router

app.include_router(product_router)
app.include_router(category_router)
app.include_router(sku_router)
