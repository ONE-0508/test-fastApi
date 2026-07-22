from unittest.mock import patch

from apps.apis.ai_sse import (
    _log_unexpected_stream_error,
    _unexpected_stream_error_message,
)


def test_log_unexpected_stream_error_records_context_and_traceback():
    exc = RuntimeError("upstream unavailable")

    with patch("apps.apis.ai_sse.LogRecord") as log_record:
        _log_unexpected_stream_error(
            "初始化对话",
            user_id=7,
            product_id=32,
            exc=exc,
        )

    log_record.assert_called_once_with(
        message=(
            "AI SSE 初始化对话失败: user_id=7, product_id=32, "
            "exception=RuntimeError: upstream unavailable"
        )
    )
    log_record.return_value.error.assert_called_once_with(exc=exc)


def test_unexpected_stream_error_message_includes_details_in_development():
    exc = RuntimeError("upstream unavailable")

    with patch("apps.apis.ai_sse.common_settings.environment", "development"):
        assert (
            _unexpected_stream_error_message(exc)
            == "AI请求失败: RuntimeError: upstream unavailable"
        )


def test_unexpected_stream_error_message_is_generic_in_production():
    with patch("apps.apis.ai_sse.common_settings.environment", "production"):
        assert _unexpected_stream_error_message(RuntimeError("secret detail")) == "未知异常"
