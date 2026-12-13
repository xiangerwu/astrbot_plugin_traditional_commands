# 繁體指令相容

[繁體中文](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/README.md) | [English](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/README.en.md)

![繁體指令相容：熟悉的寫法，相同的功能](https://raw.githubusercontent.com/xiangerwu/astrbot_plugin_traditional_commands/main/assets/intro.png)

讓 AstrBot 已支援的插件接受繁體中文指令，保留原本的簡體與英文寫法。例如 `/生圖` 與 `/生图` 會使用同一個原插件功能，不必另外記住簡體指令。

本插件只轉換已核對的指令與固定選項，不改寫提示詞、預設名稱、記憶內容或聊天文字，也不增加模型呼叫。

## 功能

- **繁體指令**：替支援的插件補上繁體入口，沿用原本的權限、參數與會話設定。
- **WebUI 繁體中文**：可選擇在核心介面新增「繁體中文」語系，保留其他語言。
- **Codex Pulse 與 AGY Pulse 繁體化**：支援設定說明、文字回覆與通知卡片，無需開啟 WebUI 語系開關。

## 安裝

需要 **AstrBot 4.30.3**（`>=4.30.3,<4.31`）與 **Python 3.12+**。請先安裝要搭配使用的上游插件。

1. 將本專案放入 `data/plugins/astrbot_plugin_traditional_commands`，或在 WebUI 上傳正式打包的 ZIP。
2. 安裝依賴並重載本插件。AstrBot 安裝時會處理 `requirements.txt`；手動安裝時，請在 AstrBot 的 Python 環境執行：

   ```bash
   python -m pip install -r requirements.txt
   ```

3. 若會話的插件範圍不是「全部」，請同時啟用目標插件與「繁體指令相容」。

不需要 API Key。停用本插件會撤回它加入的指令包裝，原始簡體入口仍可使用。

## 使用方式

照原本方式輸入指令，將已支援的名稱與固定選項改用繁體即可。

| 你輸入 | 原插件收到 | 不會改寫的內容 |
|---|---|---|
| `/生圖 雲端貓咪` | `生图 雲端貓咪` | 提示詞「雲端貓咪」 |
| `/認主 記住 我喜歡繁體中文` | `认主 记住 我喜歡繁體中文` | 記憶文字 |
| `/管理 計數器 間隔 50` | `管理 计数器 间隔 50` | 數值 50 |
| `/添加梗 詞 雲端 說明文字` | `添加梗 词 雲端 說明文字` | 梗名稱與說明 |

範例的 `/` 由 AstrBot 喚醒流程處理，也可沿用原本的喚醒前綴或 @ Bot。管理與資料修改指令仍須符合上游權限。

## 支援的插件

| 插件 | 已核對版本 | 簡體 → 繁體範例 | 對照數 | 上游倉庫 |
|---|---|---|---:|---|
| 通用生圖 | v1.8.4、v1.8.5 | 生图 → 生圖；预设 删除 → 預設 刪除 | 6 | [Railgun19457/astrbot_plugin_image_generation](https://github.com/Railgun19457/astrbot_plugin_image_generation) |
| 表情包管理器 | 5.3.5、5.3.6、5.5.2 | 表情管理 查看图库 → 表情管理 查看圖庫 | 13 | [anka-afk/astrbot_plugin_meme_manager](https://github.com/anka-afk/astrbot_plugin_meme_manager) |
| 認主 | 4.4.1、4.6.0 | 认主 档案 → 認主 檔案；记住 → 記住 | 13 | [QuanWander/astrbot_plugin_master_aware](https://github.com/QuanWander/astrbot_plugin_master_aware) |
| 可自訂好感度系統 | v4.4.16、v4.4.16-daily.1 | 查询好感度 → 查詢好感度；修改关系 → 修改關係 | 12 | Favour Ultra |
| 好感度管理 | v1.2.0 | 管理 计数器 开启 → 管理 計數器 開啟 | 9 | [wuyan1003/likability-level](https://github.com/wuyan1003/likability-level) |
| 更好的幫助 | 1.3.1、3.8.5 | 帮助 → 幫助；菜单 → 菜單 | 2 | [yuexuan6699/astrbot_plugin_help_page](https://github.com/yuexuan6699/astrbot_plugin_help_page) |
| DeepSeek 餘額 | 1.0.1 | 余额 → 餘額；收款码 → 收款碼 | 2 | [Mao19927/astrbot_plugin_dsbalance](https://github.com/Mao19927/astrbot_plugin_dsbalance) |
| 梗Wiki | 0.9.0、0.9.0+local.1 | 热梗 → 熱梗；梗插话 关 → 梗插話 關 | 16 | [Niox1337/astrbot_plugin_gengwiki](https://github.com/Niox1337/astrbot_plugin_gengwiki) |
| 群發助手 | v1.2.4 | 群发 暂停 → 群發 暫停；群发助手 → 群發助手 | 12 | [AlanBacker/astrbot_plugin_bulk_send](https://github.com/AlanBacker/astrbot_plugin_bulk_send) |
| Codex Pulse | v1.0.1 | codex 状态 → codex 狀態；codex 测试 发卡 → codex 測試 發卡 | 9 | [Eason4869/astrbot_plugin_codex_pulse](https://github.com/Eason4869/astrbot_plugin_codex_pulse) |
| AGY Pulse | 1.0.1 | agy 状态 → agy 狀態；agy 取消 → agy 退訂 | 13 | [Aperfish/astrbot_plugin_agy_pulse](https://github.com/Aperfish/astrbot_plugin_agy_pulse) |
| 傳話筒 | v2.4.9、v2.4.9+local.9 | 切换预设 → 切換預設 | 5 | [bvzrays/astrbot_plugin_chuanhuatong](https://github.com/bvzrays/astrbot_plugin_chuanhuatong) |
| 決策輪盤 | 1.0.0、1.1.1、1.1.1+tw.1 | 决定 → 決定；抽奖 → 抽獎 | 2 | [oyxning/astrbot_plugin_decision_roulette](https://github.com/oyxning/astrbot_plugin_decision_roulette) |


共 **114 筆對照**，包含 51 個指令入口、4 個既有別名與 59 個固定選項路徑，全部沿用原處理器。完整寫法見[指令對照](docs/command-catalog.md)。

原簡體、既有英文別名及已列出的簡繁混合寫法都可使用。只有表列版本會套用相容處理；遇到尚未核對的版本時，插件會記錄警告並保留原行為。

群發助手只處理指令入口與表列子指令，不轉換互動精靈的後續答案或篩選表達式。梗Wiki 指上表 Niox1337 的專案，不包含舊 `astrbot_plugin_memewiki`。

## WebUI 核心介面繁體化

此功能預設關閉。啟用步驟：

1. 在插件設定開啟 **WebUI 核心介面繁體化**（`webui_traditional_enabled`）。
2. 儲存並重載本插件，重新整理 WebUI。
3. 在語言選單選擇「繁體中文」。此選項不顯示旗幟，原「简体中文」仍可使用。

各瀏覽器分別保存語言選擇。關閉設定並重載、重新整理後，即可撤回此功能。

繁體語系使用 OpenCC，僅套用於已核對的 **4.30.3 WebUI 建置**，不修改原始 WebUI 檔案，也不改寫表單、聊天紀錄、API 回應、模型名稱或使用者輸入。第三方插件頁面、後端設定說明與程式寫死的文字可能仍是簡體。詳見[介面繁體化](docs/webui.md)。

## Codex Pulse 與 AGY Pulse 繁體化

搭配 **Codex Pulse v1.0.1** 或 **AGY Pulse 1.0.1** 時，啟用本插件即可套用繁體指令、插件名稱、設定標題與提示、文字回覆、查詢／通知／測試卡片，以及圖片失敗時的文字備援。重新整理插件設定頁即可看到翻譯。

此功能與核心 WebUI 語系開關分開運作。設定鍵、選項值、群名單、訂閱權限、通知去重、數字、時間、來源網址與 HTML 跳脫維持原樣；既有英文、簡體指令及 `/codex重置` 別名仍可使用。

AGY Pulse 可用 `/重置脈搏 狀態`、`/agy 幫助`、`/agy 測試 預定`、`/agy 訂閱` 和 `/agy 退訂`。原有 `/agy重置`、`/antigravity` 和 `/agy 取消` 仍可使用。

停用本插件可恢復原文，兩個 Pulse 外掛重載後都會自動重新套用。未知版本維持原行為，不會因此增加通知或模型呼叫。

## 使用限制

- **Discord 原生 `/` 下拉選單不會自動翻譯**；官方 4.30.3 選單也不會自動列出別名。
- 除 Codex Pulse 和 AGY Pulse 外，其他插件的設定說明與回覆仍保留原文。
- 本插件不修改其他插件檔案或保存的指令設定。已在 WebUI 移除或改名的入口不會重新啟用；繁體名稱若已被占用，保留原有路由。
- 本插件使用 AstrBot 指令篩選器的內部介面，因此限制核心版本。自訂解析方式或其他會修改相同篩選器的插件，需要另行核對。

## 文件

| 文件 | 內容 |
|---|---|
| [介面繁體化](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/webui.md) | 開關、支援建置、輸入隔離與恢復 |
| [完整對照](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/command-catalog.md)／[CSV](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/command-mappings.csv) | 支援的全部文字路徑；CSV 也是執行期映射來源 |
| [實作與依據](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/design.md) | 原路由、參數隔離、設定同步與撤回 |
| [開發與測試](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/development.md) | 重現測試、外部參考來源與已知測試邊界 |
| [驗證記錄](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/verification-plan.md) | 已執行項目與正式驗收待辦 |
| [開源與市場發布](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/publishing.md) | 敏感資料檢查、GitHub、打包與市場提交 |
| [美術來源](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/artwork.md) | 介紹圖、透明圖示及角色來源 |


## 授權

新撰寫的程式、文件與對照資料採 [MIT](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/LICENSE)。[OpenCC 純 Python 套件](https://github.com/yichen0831/opencc-python) 及其字典依各自授權提供，不隨本倉庫重新授權。不包含上游原始碼副本、私人整合修補、主機位址、設定或 API Key。上游各自保有原有授權；本專案不代表其作者或 AstrBot 官方背書。

兩張圖為非官方 AI 衍生美術；MIT 不重新授權 AstrBot 原角色與品牌。回報問題請附核心／插件版本、使用的指令與去識別化日誌，不要附秘密或聊天內容。

## 版本更新

### 0.5.0

- 新增 AGY Pulse 1.0.1 的指令、設定、文字與卡片繁體化。
- 新增傳話筒 5 筆指令與決策輪盤 2 筆別名，共增加 20 筆對照。所有補丁只在執行期間生效，不修改上游檔案。

### 0.4.0

- 適配 AstrBot 4.30.3 的指令、會話範圍與 WebUI 語系資產。
- 新增 Codex Pulse v1.0.1 的指令、設定、回覆與卡片繁體化。
- 擴充表情包管理器 5.5.2、認主 4.6.0 與更好的幫助 3.8.5 的版本相容。
- 維護時已通過 22 項本機測試，並以部署 API 核對插件狀態與繁體語系資產；Discord 指令實機互動與介面視覺驗收仍待完成。完整驗證範圍見[驗證記錄](docs/verification-plan.md)。

較早的變更請見 [Git 提交紀錄](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/commits/main/)。
