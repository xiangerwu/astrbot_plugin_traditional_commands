"""Shared Pulse localization lifecycle and the Codex Pulse display adapter."""

from contextlib import aclosing
from copy import deepcopy
from functools import wraps

from .webui import translate_text

NAME = "astrbot_plugin_codex_pulse"
VERSION = "1.0.1"


class PulseLocale:
    def __init__(self, plugins, registry, plain_type, logger):
        from opencc import OpenCC

        self.plugins = plugins
        self.registry = registry
        self.plain_type = plain_type
        self.logger = logger
        self.converter = OpenCC("s2twp")
        self.patches = []
        self.installed = []

    def text(self, value):
        return translate_text(value, self)

    def convert(self, value):
        # Pulse issues reset tickets and reloads plugins, not hairpins/overloads.
        return (
            self.converter.convert(value)
            .replace("髮卡", "發卡")
            .replace("過載", "重新載入")
            .replace("全域性", "全域")
            .replace("名單隻控制", "名單僅控制")
        )

    def card(self, value):
        if isinstance(value, str):
            return self.text(value)
        if isinstance(value, list):
            return [self.card(item) for item in value]
        if isinstance(value, tuple):
            return tuple(self.card(item) for item in value)
        if isinstance(value, dict):
            return {key: self.card(item) for key, item in value.items()}
        return value

    def result(self, result):
        for component in result.chain:
            if isinstance(component, self.plain_type):
                component.text = self.text(component.text)
        return result

    def _replace(self, owner, attr, replacement):
        original = getattr(owner, attr)
        # AstrBotConfig.__setattr__ writes configuration values, not attributes.
        object.__setattr__(owner, attr, replacement)
        self.patches.append((owner, attr, original, replacement))

    def install(self):
        for module_name, metadata in list(self.plugins.items()):
            if metadata.name != self.name or not metadata.activated:
                continue
            if metadata.version.lstrip("v") != self.version:
                self.logger.warning(
                    "[traditional_commands] %s 未核對版本，保留原文：%s",
                    self.name,
                    metadata.version,
                )
                continue
            plugin = metadata.star_cls
            if not plugin or any(owner is plugin for owner in self.installed):
                continue
            for attr in ("display_name", "desc", "short_desc"):
                value = getattr(metadata, attr, None)
                if value:
                    self._replace(metadata, attr, self.text(value))
            schema = deepcopy(metadata.config.schema)
            for item in schema.values():
                for key in ("description", "hint"):
                    if isinstance(item.get(key), str):
                        item[key] = self.text(item[key])
            self._replace(metadata.config, "schema", schema)
            self._patch_cards(plugin)
            for handler in self.registry:
                if (
                    handler.handler_module_path == module_name
                    and handler.handler_name == self.command
                ):
                    self._patch_command(handler)
            self.installed.append(plugin)
            self.logger.info(
                "[traditional_commands] %s %s 設定、文字與卡片繁體化已套用",
                self.name,
                metadata.version,
            )

    def _patch_command(self, handler):
        original = handler.handler

        @wraps(original)
        async def command(*args, **kwargs):
            async with aclosing(original(*args, **kwargs)) as results:
                async for result in results:
                    yield self.result(result)

        self._replace(handler, "handler", command)

    def uninstall(self):
        for owner, attr, original, replacement in reversed(self.patches):
            if getattr(owner, attr) is replacement:
                object.__setattr__(owner, attr, original)
        self.patches.clear()
        self.installed.clear()


class CodexPulseLocale(PulseLocale):
    name = NAME
    version = VERSION
    command = "codex"

    def _patch_cards(self, plugin):
        original_render = plugin.cards.render

        @wraps(original_render)
        async def render(card, render_html):
            async def localized_html(template, data, **kwargs):
                # Only this reviewed template passes here, never user HTML.
                template = self.text(template).replace('lang="zh-CN"', 'lang="zh-TW"')
                template = template.replace("Noto Sans CJK SC", "Noto Sans CJK TC")
                template = template.replace("Source Han Sans SC", "Source Han Sans TC")
                template = template.replace("PingFang SC", "PingFang TC")
                return await render_html(template, data, **kwargs)

            # Translate before the upstream cache key and HTML escaping are applied.
            return await original_render(self.card(card), localized_html)

        self._replace(plugin.cards, "render", render)
        original_message = plugin.card_message

        @wraps(original_message)
        async def card_message(*args, **kwargs):
            # Includes image source captions and the upstream text fallback.
            return self.result(await original_message(*args, **kwargs))

        self._replace(plugin, "card_message", card_message)
