"""一条龙收尾应用：按配置关闭绝区零，再让电脑睡眠 / 关机 / 什么都不做。

配置里的收尾动作（after_action）：
1. 关闭游戏并睡眠（默认）：先关游戏，再让电脑进入睡眠；
2. 关闭游戏并关机：先关游戏，再关闭电脑（留 60 秒，shutdown /a 可取消）；
3. 自定义（custom_action）：仅关闭游戏 / 仅睡眠 / 仅关机，只做一件。

关游戏的流程：
1. 先让游戏窗口正常关闭（和界面的「关闭游戏」同一条路径），最多等 30 秒；
2. 仍然活着就 taskkill /F 强制结束进程。

两个关键设计（改之前先看清楚）：
- need_check_game_win=False：不检查窗口、也不会「打开并进入游戏」，
  否则一个收尾任务反而会把游戏重新拉起来。
- 工厂的 create_run_record 返回 None：本应用没有每日运行记录，
  一条龙不会因为「今日已完成」把它跳过，每次都会执行到它。
"""

from __future__ import annotations

import os
import time

from one_dragon.base.operation.application import application_const
from one_dragon.base.operation.operation_edge import node_from
from one_dragon.base.operation.operation_node import operation_node
from one_dragon.base.operation.operation_round_result import OperationRoundResult
from one_dragon.utils import cmd_utils
from one_dragon.utils.log_utils import log
from zzz_od.application.zzz_application import ZApplication
from zzz_od.context.zzz_context import ZContext

from . import const
from .config import CloseGameAndSleepConfig

# 正常关闭的等待上限（秒）与轮询间隔（秒）
CLOSE_WAIT_SECONDS = 30
CLOSE_POLL_INTERVAL = 1.0
# 强制结束后再等的上限（秒）
KILL_WAIT_SECONDS = 10
# 关机前留给用户反悔的时间（秒）；期间 shutdown /a 可以取消
SHUTDOWN_DELAY_SECONDS = 60
# 读不到配置时的兜底进程名
DEFAULT_GAME_EXE = 'ZenlessZoneZero.exe'


class CloseGameAndSleepApp(ZApplication):

    """收尾应用：按配置关游戏、睡眠或关机。"""

    def __init__(self, ctx: ZContext):
        ZApplication.__init__(
            self,
            ctx,
            const.APP_ID,
            op_name=const.APP_NAME,
            need_check_game_win=False,
        )
        # 每次运行新读一次配置：界面上改完，下一次一条龙就生效
        self.config: CloseGameAndSleepConfig = self.ctx.run_context.get_config(
            app_id=const.APP_ID,
            instance_idx=self.ctx.current_instance_idx,
            group_id=application_const.DEFAULT_GROUP_ID,
        )

    @property
    def _game_running(self) -> bool:
        """游戏窗口是否还在（控制器没初始化时视为不在运行）。"""
        controller = self.ctx.controller
        return controller is not None and controller.is_game_window_ready

    @operation_node(name='关闭游戏', is_start_node=True)
    def close_game(self) -> OperationRoundResult:
        """先走正常关闭，等窗口消失。"""
        if not self.config.need_close_game:
            return self.round_success(status='按配置不关闭游戏')

        if not self._game_running:
            return self.round_success(status='游戏未运行')

        self.ctx.controller.close_game()
        deadline = time.time() + CLOSE_WAIT_SECONDS
        while time.time() < deadline:
            if self.ctx.run_context.is_context_stop:
                return self.round_success(status='收到停止,不再等待')
            if not self._game_running:
                return self.round_success(status='游戏已退出')
            time.sleep(CLOSE_POLL_INTERVAL)
        return self.round_success(status='正常关闭超时')

    @node_from(from_name='关闭游戏')
    @operation_node(name='结束残留进程', screenshot_before_round=False)
    def kill_game_process(self) -> OperationRoundResult:
        """正常关闭没成,按进程名强制结束。"""
        if not self.config.need_close_game:
            return self.round_success(status='按配置不关闭游戏')

        if not self._game_running:
            return self.round_success(status='无残留进程')

        exe_name = self._game_exe_name()
        log.info('正常关闭超时,强制结束进程 %s', exe_name)
        cmd_utils.run_command(['taskkill', '/F', '/IM', exe_name])

        deadline = time.time() + KILL_WAIT_SECONDS
        while time.time() < deadline:
            if not self._game_running:
                return self.round_success(status='进程已结束')
            time.sleep(CLOSE_POLL_INTERVAL)
        return self.round_success(status='进程仍在运行,继续执行收尾动作')

    @node_from(from_name='结束残留进程')
    @operation_node(name='执行收尾动作', screenshot_before_round=False)
    def do_after_action(self) -> OperationRoundResult:
        """按配置让电脑睡眠、关机,或者什么都不做。"""
        action = self.config.pc_action
        if action == const.PC_ACTION_NONE:
            return self.round_success(status='仅关闭游戏,不执行后续动作')

        if action == const.PC_ACTION_SLEEP:
            log.info('一条龙收尾:请求系统进入睡眠')
            try:
                cmd_utils.sleep_sys()
            except OSError as e:
                return self.round_fail(status=f'睡眠失败 {e}')
            return self.round_success(status='已请求进入睡眠')

        log.info('一条龙收尾:%s 秒后关机(期间可用 shutdown /a 取消)', SHUTDOWN_DELAY_SECONDS)
        try:
            cmd_utils.shutdown_sys(SHUTDOWN_DELAY_SECONDS)
        except OSError as e:
            return self.round_fail(status=f'关机失败 {e}')
        return self.round_success(status=f'已请求 {SHUTDOWN_DELAY_SECONDS} 秒后关机')

    def _game_exe_name(self) -> str:
        """从账号配置的游戏路径取进程名,读不到就用默认名。"""
        game_path = getattr(self.ctx.game_account_config, 'game_path', '') or ''
        name = os.path.basename(str(game_path))
        return name or DEFAULT_GAME_EXE
