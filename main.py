from astrbot.api import AstrBotConfig, logger
from astrbot.api.event import filter
from astrbot.api.message_components import Plain
from astrbot.api.star import Context, Star, StarTools
from astrbot.core.star.filter.command import CommandFilter
from astrbot.core.star.filter.command_group import CommandGroupFilter
from astrbot.core.star.star import star_map
from astrbot.core.star.star_handler import star_handlers_registry

from .core.agy_pulse import AgyPulseLocale
from .core.codex_pulse import CodexPulseLocale
from .core.runtime import Compatibility
from .core.webui import WebUILocale


class TraditionalCommandsPlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        self.config = config
        self.webui = None
        self.pulse_locales = []
        self.compatibility = Compatibility(
            star_handlers_registry, star_map, CommandFilter, CommandGroupFilter, logger
        )

    async def initialize(self):
        self.compatibility.install()
        try:
            for locale in (CodexPulseLocale, AgyPulseLocale):
                adapter = locale(star_map, star_handlers_registry, Plain, logger)
                self.pulse_locales.append(adapter)
                adapter.install()
        except ImportError:
            logger.warning("[traditional_commands] 缺少 OpenCC，Pulse 外掛保留原文。")
        if self.config.get("webui_traditional_enabled", False):
            from astrbot.dashboard.services.static_file_service import StaticFileService

            self.webui = WebUILocale(
                StaticFileService,
                StarTools.get_data_dir("astrbot_plugin_traditional_commands") / "webui",
                logger,
            )
            try:
                self.webui.install()
            except ImportError:
                logger.warning(
                    "[traditional_commands] 缺少 OpenCC，WebUI 保持原樣；請安裝 requirements.txt。指令相容繼續運作。"
                )

    @filter.on_plugin_loaded()
    async def plugin_loaded(self, metadata):
        self.compatibility.install()
        for adapter in self.pulse_locales:
            adapter.install()

    async def terminate(self):
        for adapter in reversed(self.pulse_locales):
            adapter.uninstall()
        if self.webui:
            self.webui.uninstall()
        self.compatibility.uninstall()
