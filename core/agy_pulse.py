"""Runtime display adapter for AGY Pulse 1.0.1."""

from functools import wraps
from types import SimpleNamespace

from .codex_pulse import PulseLocale

SAMPLES = {
    "Gemini pool capacity was expanded.": "Gemini 模型池容量已擴充。",
    "This announcement is sample copy.": "這是一則示範公告。",
    "Sample announcement: Gemini and Argon quotas have been reset for everyone.": "示範公告：所有使用者的 Gemini 與 Argon 額度已重置。",
    "Thanks for trying the new model lineup!": "感謝試用新的模型陣容！",
    "Sample promise: we’ll reset the Gemini pool after the next rollout completes.": "示範承諾：下一次更新完成後，我們將重置 Gemini 模型池。",
    "Sample signal: the team is monitoring load after the model launch.": "示範訊號：團隊正在監控模型上線後的負載。",
    "Sample announcement: the Gemini pool was reset after the service recovered.": "示範公告：服務恢復後，Gemini 模型池已重置。",
    "Sample announcement: Gemini quotas were reset during the rollout.": "示範公告：更新期間已重置 Gemini 額度。",
}


class AgyPulseLocale(PulseLocale):
    name = "astrbot_plugin_agy_pulse"
    command = "agy"
    version = "1.0.1"

    def text(self, value):
        # The URL protector also captures the unspaced clause after this URL.
        return super().text(
            value.replace(
                "https://your-provider.example/v1，或填写完整 chat/completions URL。",
                "https://your-provider.example/v1，或填寫完整 chat/completions URL。",
            )
        )

    def convert(self, value):
        for source, translated in SAMPLES.items():
            value = value.replace(source, translated)
        return (
            self.converter.convert(value)
            .replace("型別", "類型")
            .replace("引數過多", "參數過多")
            .replace("覆蓋套餐", "適用方案")
            .replace("使用者反饋", "使用者回饋")
            .replace("非實時資料", "非即時資料")
            .replace("Data from agyresets.com", "資料來源：agyresets.com")
        )

    def _patch_command(self, handler):
        if getattr(handler, "desc", None):
            self._replace(handler, "desc", self.text(handler.desc))
        super()._patch_command(handler)

    def _patch_cards(self, plugin):
        renderer = plugin.renderer
        template = (
            renderer.template.replace('lang="zh-CN"', 'lang="zh-TW"')
            .replace("PingFang SC", "PingFang TC")
            .replace("Microsoft YaHei", "Microsoft JhengHei")
            .replace("Noto Sans CJK SC", "Noto Sans CJK TC")
            .replace("Noto Sans SC", "Noto Sans TC")
            .replace("公告与观察", "公告與觀察")
            .replace("<footer>Data from ", "<footer>資料來源：")
        )
        self._replace(renderer, "template", template)
        original = plugin.presentation._view

        @wraps(original)
        def localized_view(*args, **kwargs):
            # Queries, samples and background notifications share this boundary.
            # The renderer still escapes the localized data and owns its cache.
            view = original(*args, **kwargs)
            return SimpleNamespace(
                data=self.card(view.data),
                text=lambda: self.text(view.text()),
                link_text=lambda: self.text(view.link_text()),
            )

        self._replace(plugin.presentation, "_view", localized_view)
