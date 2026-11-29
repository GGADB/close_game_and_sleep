from __future__ import annotations

from typing import TYPE_CHECKING

from one_dragon.base.operation.application.application_config import ApplicationConfig
from one_dragon.base.operation.application.application_factory import ApplicationFactory
from one_dragon.base.operation.application_base import Application
from one_dragon.base.operation.application_run_record import AppRunRecord

from . import const
from .app import CloseGameAndSleepApp
from .config import CloseGameAndSleepConfig

if TYPE_CHECKING:
    from zzz_od.context.zzz_context import ZContext


class CloseGameAndSleepFactory(ApplicationFactory):

    def __init__(self, ctx: ZContext):
        ApplicationFactory.__init__(self, const)
        self.ctx: ZContext = ctx

    def create_application(self, instance_idx: int, group_id: str) -> Application:
        return CloseGameAndSleepApp(self.ctx)

    def create_config(self, instance_idx: int, group_id: str) -> ApplicationConfig:
        return CloseGameAndSleepConfig(
            instance_idx=instance_idx,
            group_id=group_id,
        )

    def create_run_record(self, instance_idx: int) -> AppRunRecord | None:
        """不建运行记录:本应用每次一条龙都要跑到,不能被「今日已完成」跳过。"""
        return None
