"""Exercise reviewed upstream rendering/commands without notifying any real group."""

import ast
import asyncio
import html
import json
import logging
import os
import tempfile
import unittest
from collections import OrderedDict
from copy import deepcopy
from pathlib import Path
from time import monotonic
from types import SimpleNamespace as NS
from urllib.parse import urlsplit

from test_astrbot import load_definitions

from core.codex_pulse import NAME, CodexPulseLocale

REFERENCE = os.environ.get("ASTRBOT_REFERENCE")


class Plain:
    def __init__(self, text):
        self.text = text


class Chain:
    def __init__(self):
        self.chain = []

    def message(self, text):
        self.chain.append(Plain(text))
        return self

    def url_image(self, url):
        self.chain.append(NS(url=url))
        return self

    def use_t2i(self, value):
        return self


class Config(dict):
    def __setattr__(self, key, value):
        self[key] = value


@unittest.skipUnless(REFERENCE, "Set ASTRBOT_REFERENCE for actual Codex Pulse sources")
class PulseTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="codex-pulse-locale-")
        self.addCleanup(self.temp.cleanup)
        root = Path(self.temp.name)
        reference = Path(REFERENCE)
        for target, source in (
            ("templates/reset_card.html", "templates__reset_card.html"),
            ("assets/openai.svg", "assets__openai.svg"),
        ):
            path = root / target
            path.parent.mkdir(exist_ok=True)
            path.write_bytes((reference / ("codex-pulse-" + source)).read_bytes())
        ns = {
            "asyncio": asyncio,
            "html": html,
            "json": json,
            "OrderedDict": OrderedDict,
            "monotonic": monotonic,
            "urlsplit": urlsplit,
            "ROOT": root,
            "RENDER_TIMEOUT": 12,
            "MessageChain": Chain,
            "logger": logging.getLogger("pulse-test"),
        }
        load_definitions("codex-pulse-card_renderer.py", ns)
        for name in ("card_message", "codex"):
            source = reference / "codex-pulse-main.py"
            node = next(
                n
                for n in ast.walk(ast.parse(source.read_text(encoding="utf-8")))
                if isinstance(n, ast.AsyncFunctionDef) and n.name == name
            )
            node.decorator_list = []
            tree = ast.Module(
                body=[
                    ast.ImportFrom(
                        module="__future__",
                        names=[ast.alias(name="annotations")],
                        level=0,
                    ),
                    node,
                ],
                type_ignores=[],
            )
            exec(compile(ast.fix_missing_locations(tree), str(source), "exec"), ns)  # noqa: S102 - reviewed upstream definitions in isolated tests
        config = Config(
            query_output="image",
            notification_output="image",
            send_source_links=True,
            group_mode="whitelist",
            group_ids=["host:GroupMessage:123"],
            enabled=True,
        )
        object.__setattr__(
            config,
            "schema",
            json.loads(
                (reference / "codex-pulse-_conf_schema.json").read_text(
                    encoding="utf-8"
                )
            ),
        )
        self.plugin = NS(cards=ns["CardRenderer"](), config=config)
        self.plugin.card_message = ns["card_message"].__get__(self.plugin)
        self.handler = NS(
            handler=ns["codex"].__get__(self.plugin),
            handler_name="codex",
            handler_module_path="data.plugins." + NAME + ".main",
        )
        self.meta = NS(
            name=NAME,
            activated=True,
            version="v1.0.1",
            star_cls=self.plugin,
            config=config,
            display_name="重置脉搏",
            desc="查询与预告",
            short_desc=None,
        )
        self.locale = CodexPulseLocale(
            {self.handler.handler_module_path: self.meta},
            [self.handler],
            Plain,
            ns["logger"],
        )
        self.addCleanup(self.locale.uninstall)
        self.ns = ns

    async def test_settings_commands_and_restore(self):
        self.assertEqual(
            self.locale.text("发卡；重载插件；全局重置 https://example.test/发卡/重载"),
            "發卡；重新載入外掛；全域重置 https://example.test/发卡/重载",
        )
        before = dict(self.plugin.config)
        schema = self.plugin.config.schema
        original = self.handler.handler
        self.locale.install()
        self.locale.install()
        self.assertEqual(self.meta.display_name, "重置脈搏")
        self.assertEqual(self.plugin.config, before)
        self.assertIsNot(self.plugin.config.schema, schema)
        for name, item in schema.items():
            for key, value in item.items():
                expected = (
                    self.locale.text(value) if key in ("hint", "description") else value
                )
                self.assertEqual(self.plugin.config.schema[name][key], expected)
        event = NS(
            plain_result=lambda text: Chain().message(text),
            is_admin=lambda: False,
            get_group_id=lambda: "123",
        )
        for action, phrase in (
            ("help", "/codex 狀態"),
            ("test", "僅 AstrBot 管理員"),
            ("subscribe", "僅 AstrBot 管理員"),
        ):
            results = [r async for r in self.handler.handler(event, action)]
            self.assertIn(phrase, results[0].chain[0].text)
            if action == "help":
                self.assertIn("/直接重置/發卡/預告]", results[0].chain[0].text)
        self.assertEqual(self.plugin.config, before)
        self.locale.uninstall()
        self.assertIs(self.plugin.config.schema, schema)
        self.assertIs(self.handler.handler, original)
        self.assertEqual(self.meta.display_name, "重置脉搏")
        self.meta.version = "v1.0.2"
        self.locale.install()
        self.assertEqual(self.locale.patches, [])
        self.meta.version = "v1.0.1"
        self.locale.install()
        self.assertEqual(self.meta.display_name, "重置脈搏")

    async def test_actual_card_renderer_cache_and_fallback(self):
        captured = []

        async def render(template, data, **options):
            captured.append((template, data, options))
            return "https://images.example/card.jpg"

        self.plugin.html_render = render
        self.locale.install()
        card = {
            "title": "额度重置预告",
            "notification": True,
            "accent": "gold",
            "icon": "clock",
            "links": ["https://example.test/图?q=预测"],
            "note": "<script>图</script> & 预告",
            "probabilities": [{"value": 24.5, "display": "24.5%"}],
            "date": "2026-11-09",
            "zone": "UTC+08:00",
        }
        before = deepcopy(card)
        message = await self.plugin.card_message(card, "额度暂未重置")
        self.assertEqual(message.chain[0].url, "https://images.example/card.jpg")
        self.assertIn("來源與公告", message.chain[1].text)
        self.assertIn(card["links"][0], message.chain[1].text)
        template, data, options = captured[0]
        self.assertEqual(options["options"]["viewport_width"], 760)
        self.assertTrue(options["return_url"])
        self.assertIn('lang="zh-TW"', template)
        self.assertIn("重置卡發放", template)
        self.assertIn("Noto Sans CJK TC", template)
        self.assertEqual(data["card"]["title"], "額度重置預告")
        self.assertIn("&lt;script&gt;圖&lt;/script&gt;", data["card"]["note"])
        self.assertEqual(data["card"]["probabilities"], card["probabilities"])
        self.assertEqual(card, before)
        await self.plugin.card_message(card, "额度暂未重置")
        self.assertEqual(len(captured), 1)
        self.plugin.cards.cache.clear()

        async def fail(*args, **kwargs):
            raise RuntimeError("render unavailable")

        self.plugin.html_render = fail
        message = await self.plugin.card_message(
            card, "额度暂未重置\nhttps://example.test/图"
        )
        self.assertEqual(message.chain[0].text, "額度暫未重置\nhttps://example.test/图")
        self.plugin.config["query_output"] = "text"
        message = await self.plugin.card_message(
            {**card, "notification": False}, "查询状态"
        )
        self.assertEqual(message.chain[0].text, "查詢狀態")


if __name__ == "__main__":
    unittest.main()
