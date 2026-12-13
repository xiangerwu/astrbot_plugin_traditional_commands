# Traditional Commands for AstrBot

[Traditional Chinese](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/README.md) | [English](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/README.en.md)

![Traditional Commands](https://raw.githubusercontent.com/xiangerwu/astrbot_plugin_traditional_commands/main/assets/intro.png)

Accept verified Traditional Chinese command spellings alongside the original Simplified Chinese commands. Both routes use the original plugin handler, permissions and argument parser. Prompts, names, remembered text and ordinary chat are not translated.

Version 0.5.0 adds runtime localization for AGY Pulse, five Message Relay commands and two Decision Roulette aliases. The patch leaves upstream files untouched and requires no extra model calls or API keys. Live Discord interactions and visual acceptance remain untested.

## Supported plugins

| Plugin | Versions | Mappings | Upstream |
|---|---|---:|---|
| Image Generation | v1.8.4, v1.8.5 | 6 | [Railgun19457/astrbot_plugin_image_generation](https://github.com/Railgun19457/astrbot_plugin_image_generation) |
| Meme Manager | 5.3.5, 5.3.6, 5.5.2 | 13 | [anka-afk/astrbot_plugin_meme_manager](https://github.com/anka-afk/astrbot_plugin_meme_manager) |
| Master Aware | 4.4.1, 4.6.0 | 13 | [QuanWander/astrbot_plugin_master_aware](https://github.com/QuanWander/astrbot_plugin_master_aware) |
| Favour Ultra | v4.4.16, v4.4.16-daily.1 | 12 | Favour Ultra |
| Likability Level | v1.2.0 | 9 | [wuyan1003/likability-level](https://github.com/wuyan1003/likability-level) |
| Help Page | 1.3.1, 3.8.5 | 2 | [yuexuan6699/astrbot_plugin_help_page](https://github.com/yuexuan6699/astrbot_plugin_help_page) |
| DeepSeek Balance | 1.0.1 | 2 | [Mao19927/astrbot_plugin_dsbalance](https://github.com/Mao19927/astrbot_plugin_dsbalance) |
| GengWiki | 0.9.0, 0.9.0+local.1 | 16 | [Niox1337/astrbot_plugin_gengwiki](https://github.com/Niox1337/astrbot_plugin_gengwiki) |
| Bulk Send | v1.2.4 | 12 | [AlanBacker/astrbot_plugin_bulk_send](https://github.com/AlanBacker/astrbot_plugin_bulk_send) |
| Codex Pulse | v1.0.1 | 9 | [Eason4869/astrbot_plugin_codex_pulse](https://github.com/Eason4869/astrbot_plugin_codex_pulse) |
| AGY Pulse | 1.0.1 | 13 | [Aperfish/astrbot_plugin_agy_pulse](https://github.com/Aperfish/astrbot_plugin_agy_pulse) |
| Message Relay | v2.4.9, v2.4.9+local.9 | 5 | [bvzrays/astrbot_plugin_chuanhuatong](https://github.com/bvzrays/astrbot_plugin_chuanhuatong) |
| Decision Roulette | 1.0.0, 1.1.1, 1.1.1+tw.1 | 2 | [oyxning/astrbot_plugin_decision_roulette](https://github.com/oyxning/astrbot_plugin_decision_roulette) |

The 114 mappings cover 51 command entries, four existing aliases and 59 fixed keyword paths. See the [complete catalog](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/command-catalog.md).

## Installation

Requires AstrBot 4.30.3 (`>=4.30.3,<4.31`) and Python 3.12+. Install the desired upstream plugins first. Place this directory at `data/plugins/astrbot_plugin_traditional_commands`, or upload the packaged ZIP in AstrBot, then reload this plugin. Enable both this plugin and the target plugin in restricted configuration profiles.

Install `requirements.txt` in the AstrBot Python environment if installing manually.

Original Simplified Chinese commands and existing English aliases remain available. Only the original parser and handler receive the normalized command. Arguments remain unchanged. AstrBot continues to enforce wake prefixes, permissions and target plugin/session activation.

## Optional WebUI conversion

Enable `webui_traditional_enabled` (off by default), save/reload this plugin, and refresh the page. Select the new “Traditional Chinese” option (blank flag). The original Simplified Chinese option remains available. Disable, reload and refresh to restore the original text.

The reviewed 4.30.3 main asset gains a locale loader and menu entry, backed by a separate translated locale copy. Original files remain untouched. The server-wide switch makes the option available; each browser stores its own language choice. No DOM manipulation, input-field processing, chat rewriting or API response translation is performed. Unknown dashboard builds fall back to the original asset. Hard-coded labels and third-party plugin pages/descriptions may remain Simplified Chinese. See [WebUI details](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/webui.md).

## Pulse localization

The patch covers Codex Pulse and AGY Pulse, both at version 1.0.1. It localizes commands, plugin metadata, configuration descriptions/hints, text replies, query/notification/test cards, and text fallback. It applies while this compatibility plugin is enabled, independently of the core WebUI language option. Refresh the configuration page after reload.

Runtime adapters preserve setting keys/values, group policy, administrator checks, notification deduplication, numbers, timestamps, source URLs and HTML escaping. Existing English and Simplified commands and existing aliases, including `/antigravity`, remain usable. No additional notifications or model calls are introduced. Unloading restores the original display; reloading either Pulse plugin reapplies the patch. Unknown releases are skipped.

## Compatibility boundaries

- Runtime wrappers do not modify upstream files or persisted aliases. Disabling this plugin removes its own wrappers.
- Removed or renamed original routes are not recreated. Existing command-name collisions keep their native routing.
- Unknown target versions are skipped with a warning; the original commands continue working. Upgrade this compatibility plugin after the new upstream release has been reviewed.
- Discord native slash-command menus are not translated. Third-party descriptions and responses retain their original text except for the two Pulse plugins above.
- The bulk-send wizard's later answers and filter expressions are outside this patch.
- The older `astrbot_plugin_memewiki` is not supported. The GengWiki entry above refers to Niox1337's project.
- Full production alias data was unavailable through the API. Routing uses the live effective command names, not a stale inventory.

## Documentation and release

[Design](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/design.md) · [Development and tests](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/development.md) · [Verification](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/verification-plan.md) · [Publishing](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/publishing.md) · [Artwork](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/artwork.md)

New code, documents and mappings use the [MIT license](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/LICENSE). Upstream implementations and private deployment snapshots are not distributed. The unofficial AI-generated artwork references AstrBot's character; MIT does not relicense the original character or brand.
