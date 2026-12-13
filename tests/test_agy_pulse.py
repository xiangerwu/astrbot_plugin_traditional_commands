import logging
import unittest
from types import SimpleNamespace as NS

from core.agy_pulse import AgyPulseLocale


class AgyTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.schema = {
            "query_output": {
                "description": "查询消息格式",
                "hint": "例如 https://your-provider.example/v1，或填写完整 chat/completions URL。",
                "options": ["image", "text", "状态"],
                "default": "image",
            }
        }
        self.template = (
            '<html lang="zh-CN">公告与观察 {{ site|safe }}<footer>Data from '
        )
        self.plugin = NS(
            renderer=NS(template=self.template),
            presentation=NS(_view=lambda view: view),
        )
        self.metadata = NS(
            name=AgyPulseLocale.name,
            version="v1.0.1",
            activated=True,
            display_name="AGY Pulse｜Antigravity 重置脉搏",
            config=NS(schema=self.schema),
            star_cls=self.plugin,
        )

        async def command():
            yield NS(chain=[NS(text="此指令仅限 AstrBot 管理员。")])

        self.handler = NS(
            handler_module_path="agy.main",
            handler_name="agy",
            handler=command,
            desc="查询重置",
        )
        self.locale = AgyPulseLocale(
            {"agy.main": self.metadata}, [self.handler], NS, logging.getLogger("tests")
        )
        self.addCleanup(self.locale.uninstall)

    async def test_install_reload_and_restore(self):
        original = self.handler.handler
        self.locale.install()
        wrapped = self.handler.handler
        self.locale.install()
        self.assertIs(self.handler.handler, wrapped)
        self.assertIn("重置脈搏", self.metadata.display_name)
        self.assertEqual(self.handler.desc, "查詢重置")
        self.assertEqual(
            [r.chain[0].text async for r in wrapped()], ["此指令僅限 AstrBot 管理員。"]
        )
        item = self.metadata.config.schema["query_output"]
        self.assertEqual(item["description"], "查詢訊息格式")
        self.assertIn("，或填寫完整", item["hint"])
        self.assertEqual(item["options"], ["image", "text", "状态"])
        self.assertEqual(item["default"], "image")
        self.assertEqual(self.schema["query_output"]["description"], "查询消息格式")
        self.locale.uninstall()
        self.assertIs(self.handler.handler, original)
        self.assertIs(self.metadata.config.schema, self.schema)
        self.assertEqual(self.plugin.renderer.template, self.template)
        self.metadata.version = "1.0.2"
        self.locale.install()
        self.assertFalse(self.locale.patches)
        self.metadata.version = "1.0.1"
        self.locale.install()
        self.assertIn("公告與觀察", self.plugin.renderer.template)

    def test_notification_card_and_fallback(self):
        self.locale.install()
        url = "https://example.com/状态?x=1&y=2"
        stamp = "2026-12-13 12:34 UTC+08:00"
        data = {
            "title": "重置状态",
            "stats": [("累计次数", 18)],
            "stamp": stamp,
            "quote": "<b>已确认</b> & Gemini pool capacity was expanded.",
            "site": url,
        }
        view = self.plugin.presentation._view(
            NS(
                data=data,
                text=lambda: "覆盖套餐 · 所有用户",
                link_text=lambda: "Data from agyresets.com · " + url,
            )
        )
        self.assertEqual(view.data["title"], "重置狀態")
        self.assertEqual(view.data["stats"], [("累計次數", 18)])
        self.assertEqual(view.data["stamp"], stamp)
        self.assertEqual(view.data["site"], url)
        self.assertEqual(
            view.data["quote"], "<b>已確認</b> & Gemini 模型池容量已擴充。"
        )
        self.assertEqual(view.text(), "適用方案 · 所有使用者")
        self.assertEqual(view.link_text(), "資料來源：agyresets.com · " + url)
        self.assertIn("{{ site|safe }}", self.plugin.renderer.template)
        self.assertEqual(data["title"], "重置状态")
