from typing import TYPE_CHECKING

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from apps.models.base import Base, IDMixin, TimestampMixin

if TYPE_CHECKING:
    from apps.models.setting import Setting


class SettingGroup(Base, IDMixin, TimestampMixin):

    key: Mapped[str] = mapped_column(String(100), unique=True)
    display_name: Mapped[str] = mapped_column(String(100), default="")
    description: Mapped[str] = mapped_column(Text, default="")

    settings: Mapped[list["Setting"]] = relationship(back_populates="group")
