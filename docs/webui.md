# WebUI 核心介面繁體化

[返回首頁](https://github.com/xiangerwu/astrbot_plugin_traditional_commands/blob/main/README.md)

## 使用方式

1. 安裝本插件的 `requirements.txt`。AstrBot 一般安裝流程會處理依賴；手動安裝時請在 AstrBot 的 Python 環境執行 `python -m pip install -r requirements.txt`。
2. 在本插件設定開啟「WebUI 核心介面繁體化」，儲存並重載本插件。
3. 重新整理頁面，在語言選單選擇「繁體中文」。旗幟留空；原「简体中文」仍顯示簡體。選擇儲存在目前瀏覽器，重新整理後仍保留。
4. 要恢復原樣，關閉開關、重載插件並重新整理。已開啟的頁面在重新整理前會繼續使用記憶體中的舊語系。

這是伺服器層級的開關，控制所有使用者是否可選繁體；每個瀏覽器自行選擇語言。簡體、英文、日文及俄文語系檔不會改變。關閉後重新整理，先前選擇 zh-TW 的瀏覽器由官方初始化流程回退至簡體。不需重啟整個 AstrBot。

## 已確認的可行性

AstrBot 4.29.4 與 4.30.3 的核心語系使用獨立非同步 JavaScript 資料模組；靜態檔案路由在回傳資產前會呼叫 `StaticFileService.resolve_static_file()`。本插件暫時包裝這個解析方法，對已核對的主程式回傳含 zh-TW 載入器、語言選項及偏好允許清單的副本，另以固定路徑提供繁體語系。兩個副本都準備好才提供新選單。

這不是官方全站語系擴充 API，而是有限版本的執行期相容處理。原本的路徑驗證、檔案回應、壓縮與 `no-cache` 標頭仍由官方流程處理；不修改原 `data/dist`，只在主程式副本的已核對 i18n 片段加入選項，不放寬 iframe 隔離、不掃描 DOM。

目前支援的靜態資產（`core/webui.py` 的 `BUILDS`，依主程式雜湊自動選用）：

| 核心 | 語系檔 | 語系 SHA-256 | 主程式 | 主程式 SHA-256 |
|---|---|---|---|---|
| AstrBot 4.29.4 | `assets/index-Bs76R583.js` | `08972d27cc3f86f6c591728aae427491626e73e24e324abcd94a6fa2f2873c31` | `assets/index-G8Mkbqos.js` | `046e8be9ca52b35001407c5755995d80b5d7abd6d892f7e6e2717315b9b9b190` |
| AstrBot 4.30.3 | `assets/zh-CN-Rfib2rQE.js` | `e284ab5037dcf6bb07650fb2509dbe761d8882da386a04971803b09634b7b82f` | `assets/index-CIndWauL.js` | `eace201e832721415d21ea8d7290af7c4f8f37ba443d644dae69bf34b5caaac7` |

新語系路徑兩版相同：`assets/traditional-commands-zh-TW.js`。4.30.3 的語系檔改名為 `zh-CN-*.js`，主程式中的語言選項與偏好允許清單字串與 4.29.4 相同，只有載入器引用的檔名不同；三段替換次數仍為 1／1／2。

新增建置時：取出主程式與 `zh-CN` 語系檔計算 SHA-256，確認載入器、選項與允許清單三段字串及出現次數，於 `BUILDS` 新增一筆，並以 `ASTRBOT_REFERENCE_4303` 這類參考目錄（`webui-main.js`、`webui-zh-CN.js`）跑測試。

相同核心版本也可能有不同 WebUI 建置。路徑或內容不符時保留原檔，不能只靠版本號推定相容；新增建置前需重新審閱語系資產與跑完整測試。

## 保留哪些內容

文字轉換僅用於獨立繁體語系模組的顯示字串，使用 OpenCC `s2twp`。物件鍵名、程式結構、非字串值、插值占位符、網址、內嵌程式碼、HTML 標籤及跳脫序列保持不變。原翻譯函式之後才代入使用者名稱等動態值，因此動態內容不會送進 OpenCC。

下列內容不進入這個轉換流程：

- 表單值、輸入框、API Key、模型名稱、會話名稱。
- 聊天訊息、生成結果、記憶資料、API 回應。
- 其他 JavaScript、HTML、JSON 或圖片資產。
- 第三方插件自己的頁面、設定說明及回覆文字。

除了新增語言選單項目，本版不翻譯核心程式中寫死的標籤。因此可能同時看到繁體與簡體，不宣稱整個生態系全部繁體化。翻譯採自動字形／用詞轉換，不等於逐句人工校訂的官方繁體語系。

## 開關與檔案

轉換副本放在 AstrBot `plugin_data/astrbot_plugin_traditional_commands/webui/`，不放入公開倉庫。關閉或卸載時撤回本插件的解析包裝，原語系立即恢復供應；不刪除原始 WebUI 或使用者資料。

缺少 OpenCC、未知內容或副本寫入失敗時，維持原 WebUI。指令相容功能仍可運作。未改變插件保存的簡體指令及其他配置。

## 驗證與限制

使用實際語系模組比較完整物件結構與原官方插值函式，確認輸入的簡體、繁體、網址和 HTML 字樣原樣代入。另測開關、重複載入、撤回、路徑驗證、未知建置與磁碟寫入失敗。

4.29.4：已在正式環境安裝、開啟並重載，API 取得的繁體語系檔與本機預期位元組完全一致；原有 170 筆指令／事件元件資料未變，未列出載入失敗插件。全程未操作瀏覽器，所有頁面的視覺或互動驗收仍待完成。

4.30.3：WebUI 部分在實際 4.30.3 容器以等效實作驗證，主程式回應含 zh-TW 載入器、「繁體中文」選項及兩處允許清單，繁體語系檔可取得且為台灣用詞；尚未以瀏覽器確認選單操作。指令相容部分仍只核對 4.29.4，`metadata.yaml` 的版本範圍未放寬。

## 原始碼依據

- [官方語系載入表](https://github.com/AstrBotDevs/AstrBot/blob/v4.29.4/dashboard/src/i18n/translations.ts)
- [翻譯、插值與語言切換](https://github.com/AstrBotDevs/AstrBot/blob/v4.29.4/dashboard/src/i18n/composables.ts)
- [靜態檔案解析](https://github.com/AstrBotDevs/AstrBot/blob/v4.29.4/astrbot/dashboard/services/static_file_service.py)
- [靜態回應與快取](https://github.com/AstrBotDevs/AstrBot/blob/v4.29.4/astrbot/dashboard/api/static_files.py)
- [官方插件頁面機制](https://github.com/AstrBotDevs/AstrBot/blob/v4.29.4/docs/zh/dev/star/guides/plugin-pages.md)
- [OpenCC 純 Python 轉換器與授權](https://github.com/yichen0831/opencc-python)
