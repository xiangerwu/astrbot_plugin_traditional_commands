# 開發與測試

[返回首頁](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/README.md)

## 目錄

- `main.py`：AstrBot 初始化、插件載入通知及撤回。
- `core/webui.py`：只回傳已核對語系資產的繁體副本，原檔與 API 不變。
- `core/runtime.py`：精確詞元轉換、原篩選器／處理器包裝。
- `docs/command-mappings.csv`：唯一執行期對照來源，不可在打包時省略。
- `tests/`：標準函式庫 unittest，無額外測試框架。
- `assets/intro.png`、`logo.png`：介紹橫幅與透明列表圖示。

## 基本檢查

在專案根目錄執行（先以 `python -m pip install -r requirements.txt` 安裝 OpenCC）：

```bash
python -m unittest discover -s tests -v
python -m pytest -q  # 另需 pytest
python -m py_compile main.py core/agy_pulse.py core/codex_pulse.py core/runtime.py
ruff check .
ruff format --check .
```

未設定 `ASTRBOT_REFERENCE` 時只執行 7 項獨立測試，19 項原始碼整合測試會明確跳過；不能把這次結果稱為全部整合通過。

## 完整整合測試

測試會從受信任的上游來源以 AST 載入定義，移除匯入與框架註冊裝飾器，保留函式主體不變。請只提供已審閱的來源。測試不呼叫模型、Discord、雲端同步或真正刪除資料。平台事件、發送及資料寫入是測試邊界替身。

將以下來源保存到同一個不提交的參考目錄，檔名需符合左欄。AstrBot 來源一律使用 **v4.30.3**；插件版本需與右欄一致。

| 本機檔名 | 上游路徑 |
|---|---|
| `astrbot__core__star__filter__command.py` | AstrBot：`astrbot/core/star/filter/command.py` |
| `astrbot__core__star__filter__command_group.py` | AstrBot：`astrbot/core/star/filter/command_group.py` |
| `permission.py` | AstrBot：`astrbot/core/star/filter/permission.py` |
| `star_handler.py` | AstrBot：`astrbot/core/star/star_handler.py` |
| `astrbot__core__pipeline__waking_check__stage.py` | AstrBot：`astrbot/core/pipeline/waking_check/stage.py` |
| `master-aware-main.py` | `QuanWander/astrbot_plugin_master_aware` 4.4.1 的 `main.py` |
| `image-main.py` | `Railgun19457/astrbot_plugin_image_generation` 提交 `ec43a459690baf4c13565df9ec45b0c94de065ac` 的 `main.py` |

來源連結見[設計依據](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/docs/design.md)。可用 GitHub CLI 下載個別檔案，例如：

```bash
gh api 'repos/AstrBotDevs/AstrBot/contents/astrbot/core/star/filter/command.py?ref=v4.30.3' --jq .content | python -c 'import base64,sys; from pathlib import Path; Path("research/astrbot__core__star__filter__command.py").write_bytes(base64.b64decode(sys.stdin.read()))'
```

先建立 `research/`，其已被 `.gitignore` 忽略；依表取得其餘檔案後，Linux 執行：

```bash
ASTRBOT_REFERENCE="$PWD/research" python -m unittest discover -s tests -v
```

PowerShell：

```powershell
$env:ASTRBOT_REFERENCE = (Resolve-Path research).Path
python -m unittest discover -s tests -v
```

0.5.0 完整執行結果為 **26 項通過、0 跳過**。Windows 沙箱若限制 `asyncio` 建立本機 socketpair，測試可能卡在事件迴圈初始化；請在正常本機終端執行，不要將環境問題改成略過測試。

## 新增映射

先核對相同版本的指令註冊、手動解析與權限流程，再修改 CSV，重跑完整測試並同步 README 與完整對照表。保留所有原寫法。版本升級需重新核對，不能單純移除版本限制。

## WebUI 整合測試補充

本機測試需要 Node.js（只用來載入語系資料、執行官方插值與語言切換函式，不是插件執行期依賴）。同一個參考目錄另需下列檔案：

| 本機檔名 | 來源 |
|---|---|
| `webui-main.js` | 已核對的 WebUI `assets/index-CIndWauL.js`，SHA-256 見 `core/webui.py` |
| `webui-zh-CN.js` | 已核對的 WebUI `assets/zh-CN-Rfib2rQE.js`，SHA-256 見 `core/webui.py` |
| `astrbot__dashboard__services__static_file_service.py` | AstrBot v4.30.3：`astrbot/dashboard/services/static_file_service.py` |
| `dashboard__src__i18n__composables.ts` | AstrBot v4.30.3：`dashboard/src/i18n/composables.ts` |

未提供參考檔或 Node.js 時，4 項 WebUI 整合測試會跳過。完整驗證比較全部語系物件鍵名、非字串值、插值參數與程式骨架，並執行官方 `t()` 的原邏輯，確認使用者提供的文字未改寫。測試只用 API 取得的靜態原始碼與本機程序，不操作瀏覽器；不等於全部頁面已完成視覺驗收。

請以二進位模式保存 HTTP 取得的參考資產，避免 Windows 自動把 LF 改成 CRLF，造成與正式資產的 SHA-256 不符。

CSV 的 `version` 欄位可用 `|` 列出多個已逐一核對的版本，例如 `5.3.5|5.3.6`；不表示版本範圍或自動接受後續更新。13 條表情包管理器映射共用相同指令邏輯。

## Codex Pulse（0.3.0 起）

`core/codex_pulse.py` 僅支援 v1.0.1。修改 `metadata.config.schema` 的執行期副本，且使用 `object.__setattr__`，避免 AstrBotConfig 將 schema 寫進設定值。渲染器在原快取與 HTML 跳脫之前接收繁體卡片資料；文字回覆在原權限及業務流程完成後轉換。來源網址、程式片段及模板控制碼共用現有 `translate_text` 保護。

同一參考目錄增加 `codex-pulse-main.py`、`codex-pulse-card_renderer.py`、`codex-pulse-_conf_schema.json`、`codex-pulse-templates__reset_card.html`、`codex-pulse-assets__openai.svg`，分別對應官方同名檔案／目錄。main.py Git blob 為 `ec9e3a9e01be4a844d3393775a7f3c41533f7de1`，卡片渲染器為 `f851119b960a2d6c8163ea46ced511eae6ffeaa3`。

新增整合測試驗證真實指令參數、別名、管理員限制、12 項設定 schema 與值隔離、真實卡片渲染流程的快取／HTML 跳脫／失敗文字備援、撤回及未知版本。測試渲染服務使用替身，不向群組發通知。

## AstrBot 4.30.3（0.4.0）

2026-12-06：22 項測試通過、0 跳過。測試使用部署中的 4.30.3 指令、喚醒階段、靜態檔服務與前端資產，另核對新版會話範圍設定和 UI 互動事件邊界。Node.js 執行實際語系切換程式，驗證繁體選單、保存選擇、切回其他語言及使用者插值內容。原語系檔與主程式檔不修改；未知建置仍保留原始介面。
