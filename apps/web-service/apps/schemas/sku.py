from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, model_validator


class SkuCreate(BaseModel):
    sku_code: str = Field(min_length=1, max_length=50, description="SKU编码")
    price: Decimal = Field(
        ge=0, max_digits=10, decimal_places=2, description="价格"
    )
    stock: int = Field(default=0, ge=0, description="库存")
    attrs: dict[str, Any] = Field(description="规格属性")
    image_url: str = Field(min_length=1, description="图片URL")


class SkuUpdate(BaseModel):
    price: Decimal | None = Field(
        default=None,
        ge=0,
        max_digits=10,
        decimal_places=2,
        description="价格",
    )
    stock: int | None = Field(default=None, ge=0, description="库存")
    attrs: dict[str, Any] | None = Field(
        default=None, description="完整规格属性，传入后整体替换"
    )
    image_url: str | None = Field(default=None, min_length=1, description="图片URL")

    model_config = ConfigDict(extra="forbid")

    @model_validator(mode="after")
    def validate_update_fields(self) -> "SkuUpdate":
        if not self.model_fields_set:
            raise ValueError("至少需要提供一个待更新字段")

        null_fields = [
            field for field in self.model_fields_set if getattr(self, field) is None
        ]
        if null_fields:
            fields = ", ".join(sorted(null_fields))
            raise ValueError(f"更新字段不能为 null: {fields}")

        return self


class SkuResponse(BaseModel):
    id: int
    product_id: int
    sku_code: str
    price: Decimal
    stock: int
    attrs: dict[str, Any]
    image_url: str

    model_config = {"from_attributes": True}
