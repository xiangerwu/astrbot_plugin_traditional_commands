import csv
import unittest
from pathlib import Path
from types import SimpleNamespace

import test_astrbot

from core.runtime import CommandEvent, replace_prefix


class PrefixTests(unittest.TestCase):
    def test_all_documented_mappings_and_originals(self):
        path = Path(__file__).parents[1] / "docs/command-mappings.csv"
        with path.open(encoding="utf-8-sig") as stream:
            rows = list(csv.DictReader(stream))
        for row in rows:
            simple, trad = row["original"], row["traditional"]
            with self.subTest(command=trad):
                payload = "  保留繁體名稱：https://例子.test/雲端?字=圖\n第二行"
                self.assertEqual(
                    replace_prefix(trad + payload, simple, trad), simple + payload
                )
                self.assertEqual(
                    replace_prefix(simple + payload, simple, trad), simple + payload
                )
                self.assertEqual(
                    replace_prefix("請使用 " + trad, simple, trad), "請使用 " + trad
                )
                self.assertEqual(
                    replace_prefix(trad + "更多", simple, trad), trad + "更多"
                )

    def test_mixed_script_whitespace_and_free_text(self):
        self.assertEqual(
            replace_prefix(
                "認主\t记忆  全部刪除", "认主 记忆 全部删除", "認主 記憶 全部刪除"
            ),
            "认主\t记忆  全部删除",
        )
        self.assertEqual(
            replace_prefix("認主 記住 刪除 雲端", "认主 记住", "認主 記住"),
            "认主 记住 刪除 雲端",
        )

    def test_view_forwards_state_without_mutating_original_text(self):
        event = SimpleNamespace(message_str="認主 檔案", role="member")
        view = CommandEvent(event, "认主 档案")
        view.role = "admin"
        self.assertEqual(event.role, "admin")
        self.assertEqual(event.message_str, "認主 檔案")
        self.assertEqual(view.get_message_str(), "认主 档案")


@unittest.skipUnless(test_astrbot.REFERENCE, "External reference required")
class ReloadTests(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.bot = bot = test_astrbot.AstrBotTests()
        bot.setUp()
        self.addCleanup(bot.tearDown)
        self.h, self.f = bot.add(
            "astrbot_plugin_help_page",
            "1.3.1",
            "帮助",
            aliases={"菜单", "help"},
            admin=True,
        )
        self.plugin = bot.plugins[self.h.handler_module_path]
        bot.runtime.install()

    async def test_revoke_and_restore(self):
        for version, active, enabled in (
            ("999.0", True, False),
            ("1.3.1", True, True),
            (None, True, False),
            ("3.8.5", True, True),
            ("3.8.5", False, False),
            ("3.8.5", True, True),
        ):
            with self.subTest(version=version, active=active):
                self.plugin.version, self.plugin.activated = version, active
                self.bot.runtime.install()
                event = test_astrbot.Event("幫助")
                event.is_at_or_wake_command = True
                self.assertEqual(bool(self.f.filter(event, self.bot.config)), enabled)
                self.bot.calls.clear()
                await self.bot.dispatch("/菜單")
                await self.bot.dispatch("/幫助", sender="member")
                await self.bot.dispatch("/幫助", session_disabled=True)
                await self.bot.dispatch("/help")
                self.assertEqual(
                    self.bot.calls,
                    ([("菜单", {})] if enabled else [])
                    + ([("help", {})] if active else []),
                )

    async def test_reload_keeps_other_commands_and_profile_limits(self):
        bot = self.bot
        bot.add("astrbot_plugin_master_aware", "4.4.1", "认主", aliases={"owner"})
        self.plugin.version = "999.0"
        with self.assertLogs(bot.runtime.logger, "WARNING") as logs:
            bot.runtime.install()
            bot.runtime.install()
        self.assertEqual(len(logs.records), 1)
        await bot.dispatch("/owner 檔案  雲端")
        self.plugin.version = "3.8.5"
        bot.runtime.install()
        await bot.dispatch("/認主 檔案  雲端")
        bot.config["plugin_set"] = [self.plugin.name]
        await bot.dispatch("/幫助")
        await bot.dispatch("/帮助")
        self.assertEqual(
            bot.calls, [("认主 档案  雲端", {}), ("认主 档案  雲端", {}), ("帮助", {})]
        )

    async def test_pending_event_does_not_cross_versions(self):
        event = test_astrbot.Event("/幫助")
        await self.bot.stage.process(event)
        self.assertIn(self.h, event.get_extra("activated_handlers"))
        self.plugin.version = "3.8.5"
        self.bot.runtime.install()
        await self.h.handler(event)
        await self.bot.dispatch("/幫助")
        self.assertEqual(self.bot.calls, [("幫助", {}), ("帮助", {})])

    async def test_third_party_wrappers_survive_revocation(self):
        inner_filter, inner_handler = self.f.filter, self.h.handler

        def outer_filter(*args):
            return inner_filter(*args)

        def outer_handler(*args, **kwargs):
            return inner_handler(*args, **kwargs)

        self.f.filter, self.h.handler = outer_filter, outer_handler
        self.plugin.version = "999.0"
        for action in (self.bot.runtime.install, self.bot.runtime.uninstall):
            action()
            self.assertIs(self.f.filter, outer_filter)
            self.assertIs(self.h.handler, outer_handler)
            self.bot.calls.clear()
            await self.bot.dispatch("/幫助")
            await self.bot.dispatch("/帮助")
            self.assertEqual(self.bot.calls, [("帮助", {})])

    async def test_replacements_release_old_handlers(self):
        bot = self.bot
        size = len(bot.runtime.patches)
        for _ in range(100):
            self.plugin.version = "999.0"
            bot.runtime.install()
            self.assertFalse(bot.runtime.patches)
            self.plugin.version = "3.8.5"
            bot.runtime.install()
            bot.registry.remove(self.h)
            old, original = self.h, self.h.handler.__wrapped__
            self.h, self.f = bot.add(self.plugin.name, "1.3.1", "帮助")
            self.plugin = bot.plugins[self.h.handler_module_path]
            bot.runtime.install()
            self.assertLessEqual(len(bot.runtime.patches), size)
            self.assertIs(old.handler, original)
            bot.calls.clear()
            await bot.dispatch("/幫助")
            self.assertEqual(bot.calls, [("帮助", {})])


if __name__ == "__main__":
    unittest.main()
