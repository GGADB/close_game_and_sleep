"""关闭游戏并睡眠 - 常量（插件身份与运行行为）。

APP_ID 是插件身份的唯一来源，目录名只用于定位。
PRIORITY 只影响「默认顺序」：现有应用最大是 3000，这里取 9999，
让本应用在一条龙默认列表里排到最后（新插件首次出现时仍然是未勾选状态）。
"""

APP_ID = 'close_game_and_sleep'
APP_NAME = '关闭游戏并睡眠'
DEFAULT_GROUP = True   # 进入一条龙应用列表
PRIORITY = 9999        # 默认排序放在最后
NEED_NOTIFY = False    # 收尾任务，不发通知

# ── 收尾动作（存进配置文件的字符串值）────────────────────────────
# 改这里的字面量等于改配置格式：老配置文件读不到新值时会回落到默认项，不会报错。
ACTION_CLOSE_AND_SLEEP = 'close_and_sleep'        # 关闭游戏并睡眠（默认）
ACTION_CLOSE_AND_SHUTDOWN = 'close_and_shutdown'  # 关闭游戏并关机
ACTION_CUSTOM = 'custom'                          # 自定义：下面三项里挑一个

CUSTOM_CLOSE_GAME = 'close_game'  # 仅关闭游戏
CUSTOM_SLEEP = 'sleep'            # 仅睡眠
CUSTOM_SHUTDOWN = 'shutdown'      # 仅关机

AFTER_ACTION_VALUES = (
    ACTION_CLOSE_AND_SLEEP,
    ACTION_CLOSE_AND_SHUTDOWN,
    ACTION_CUSTOM,
)
CUSTOM_ACTION_VALUES = (
    CUSTOM_CLOSE_GAME,
    CUSTOM_SLEEP,
    CUSTOM_SHUTDOWN,
)

# ── 电脑侧动作（配置解析后的最终结果）──────────────────────────────
PC_ACTION_SLEEP = 'sleep'
PC_ACTION_SHUTDOWN = 'shutdown'
PC_ACTION_NONE = 'none'
