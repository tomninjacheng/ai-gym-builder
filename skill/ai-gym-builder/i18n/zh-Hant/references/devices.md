# 裝置：教練怎麼拿到手錶和戒指的資料

最後確認：2026-12-15。連接器目錄、方案和國家限制經常變動。在向使用者承諾任何路徑之前，先確認他的 AI 今天提供什麼（搜尋它的連接器或應用程式目錄），把這份文件當作出發的地圖，不是最終答案。

## 最優先的規則

裝置資料是加分項。紀錄頁和定期回顧在完全沒有裝置的情況下也必須完整運作。絕不因為裝置連不上而延後課表。

技能絕不自己做裝置連結，也絕不經手裝置密碼。它依照下列順序，挑使用者的 AI 已經支援、最簡單的路徑：

1. **內建健康連結。** Claude 本身的 Apple 健康連結（iPhone 上的 Claude），或 Health Connect 連結（Android 上的 Claude）。`data_path: "builtin_health"`。
2. **現成的連接器。** AI 目錄裡的連接器，通常由第三方經營。`data_path: "connector"`。
3. **社群 MCP 伺服器。** 進階選項，給在桌面版 AI 上的技術型使用者。`data_path: "community_mcp"`。絕不當預設。
4. **匯出檔。** 從裝置的 App 匯出一次的檔案，上傳到對話。`data_path: "export"`。
5. **截圖或複製貼上。** 使用者分享他在意的數字。`data_path: "screenshot"`。
6. **只用手動紀錄。** 紀錄頁的輸入欄。`data_path: "manual"`。

裝置存在 `profile.devices`（`apple_watch`、`garmin`、`whoop`、`oura`、`fitbit`、`health_connect`、`other`），路徑存在 `profile.data_path`。絕不把 token、金鑰、email 或密碼存進課表。

## 快速選擇表

| 裝置（`devices`） | 目前最簡單的路徑（`data_path`） | 進階路徑（`data_path`） | 一定可行 |
|---|---|---|---|
| Garmin（`garmin`） | AI 目錄裡的連接器，第三方（`connector`） | Garmin 官方 Personal API 金鑰搭配自己架的伺服器，或非官方社群伺服器，見下方警告（`community_mcp`）。Duet 使用者：從 Claude Desktop 轉送的 Garmin 中繼 | 截圖、手動 |
| Apple Watch / Apple 健康（`apple_watch`） | iPhone 上 Claude 內建的 Apple 健康連結，有國家和方案限制（`builtin_health`） | 匯出檔（`export`），或會推送資料的付費 iPhone App（`connector`） | 截圖、手動 |
| Android 手機或手錶（`health_connect`） | Claude 內建的 Health Connect 連結，限美國和付費方案（`builtin_health`） | 讀取 Health Connect 的連接器（`connector`） | 截圖、手動 |
| Whoop（`whoop`） | AI 目錄裡的連接器，第三方（`connector`） | Whoop 官方 API 搭配自己架的伺服器（`community_mcp`） | 截圖、手動 |
| Oura（`oura`） | AI 目錄裡的連接器，第三方（`connector`） | Oura 官方 API 搭配自己架的伺服器（`community_mcp`） | 截圖、手動 |
| Fitbit / Pixel Watch（`fitbit`） | 在 Android 上同步到 Health Connect，再用內建連結（`builtin_health`），或支援 Google Health 的連接器（`connector`） | Google Health API，需要開發者審查（`community_mcp`） | 截圖、手動 |
| 沒有（空清單） | 手動紀錄（`manual`） | 無 | 手動 |

每一列的「截圖」都是 `data_path: "screenshot"`，「手動」都是 `data_path: "manual"`。

## 教練實際會用到什麼

裝置的部分要保持精簡。教練是肌力教練，只需要幾個數字：

| 數字 | 放在紀錄的哪裡 | 教練怎麼用 |
|---|---|---|
| 有氧：類型、分鐘數、距離、平均和最大心率 | 紀錄的 `cardio`，`source: "device"` | 每週有氧分鐘數，以及發現腿日前一天的高強度跑步 |
| 睡眠時數 | `sleep_hours` | 解釋某次練得不好的背景。本身絕不是修改課表的理由 |
| 靜止心率或 HRV 趨勢 | 不儲存。只在定期回顧時讀取 | 只當背景。一天的下降沒有意義；持續一週以上的趨勢最多提一次 |
| 智慧體重計的體重 | `bodyweight` | 和手動輸入的體重一樣算 7 日平均 |

使用者說的優先於裝置說的。如果手錶顯示「恢復不足」，但使用者記錄精神 4 分（滿分 5）而且次數都做到了，就照使用者的。絕不用裝置數字診斷任何事。

設定時讀一次最近 2 到 4 週當作基準，之後每次定期回顧只讀新的日子。

## 技能一定要告訴使用者的事

在任何連線之前，用白話說明：

- 你選了哪條路徑、為什麼，
- 教練會看到什麼（例如：「訓練紀錄、訓練中的心率和睡眠時數」），
- 連接器或社群伺服器是第三方經營的，不是我們，使用者登入前要確定自己信任它，
- 怎麼中斷連線（下方依裝置列出），
- 你絕不會問他的裝置密碼，他也絕不應該把密碼貼進對話。

如果使用者還是貼了密碼，告訴他不要分享，不要重複它、不要存它，並建議他去改密碼。

**譯註：華語地區使用者。**

- 下面多數內建健康連結限美國使用。台灣、香港和中國大陸的使用者，多半要用連接器、截圖或手動紀錄。設定時先確認，不要先承諾。
- 中國大陸的 Garmin 帳號（Garmin Connect 中國區）和國際區是分開的。下面的連接器、Personal API 和社群伺服器是否支援中國區帳號，使用前要先確認。
- 華為、小米、OPPO 等其他品牌記成 `devices: ["other"]`，通常用截圖或手動紀錄。

---

## Garmin

### 最簡單：AI 目錄裡的連接器

有幾個第三方服務能透過一次登入，把 Garmin（和其他品牌）接到 Claude。它們用的是 Garmin 官方的合作夥伴存取權限，不是使用者的密碼。大多是付費訂閱，而且這些公司不是 Garmin。不要寫死某一家廠商：在使用者的連接器目錄搜尋「Garmin」，把找到的列出來，列表上有價格就一起給。

要告訴使用者的限制：
- 這是第三方。使用者在廠商的頁面登入，不是在對話裡。
- Garmin 官方的合作夥伴存取，在使用者第一次連線時可能只會送大約最近一個月的歷史資料。更早的資料要用匯出檔。[3]
- 中斷連線：在 AI 的設定裡移除連接器，並在 Garmin Connect 的「已連結的應用程式」裡移除該廠商。

### 進階 A（官方、不用密碼）：Garmin Personal API 金鑰

2026 年 10 月，Garmin 在 Connect 開發者計畫裡開放了個人（Personal）等級。任何 Garmin 使用者都可以在網頁版 Garmin Connect 自己建立 API 金鑰，不需要申請。[1][2] 金鑰可以讀取使用者自己的活動和健康資料，但不能把課表推送到手錶。金鑰會在使用者選的期限後失效（30 天到一年），之後要再建一把。[2][4]

Garmin 本身沒有為此提供 AI 連接器。有使用個人金鑰的社群伺服器（例如 `garmin-personal-mcp`，開源，和 Garmin 無關）。[4] 它們跑在使用者自己的電腦上，或使用者為了手機使用而自己架的伺服器上。這仍然是技術型的路徑，但比進階 B 安全，因為使用者的密碼從不離開 Garmin。

使用者怎麼建立金鑰（由他自己做）：在網頁版登入 Garmin Connect，打開「設定」，再到「Personal API Key」，選「Create Key」，接受條款，選擇有效期限，然後複製。Garmin 只會顯示金鑰一次。[1]

中斷連線：在同一個 Garmin 頁面刪除金鑰，再從 AI App 移除伺服器。

個人等級只用於一個人自己的資料、搭配自己執行的工具。不允許分享金鑰，或用個人金鑰為其他人提供服務。[2][4]

### 進階 B（非官方）：社群 Garmin MCP 伺服器

**絕不把它當預設。只提供給主動要求技術選項、使用能跑本機 MCP 伺服器的桌面版 AI，而且已經讀過下方警告的使用者。**

`garmin_mcp`（github.com/Taxuspt/garmin_mcp，MIT 授權）讓 AI App 取得 100 多個 Garmin 工具：活動、睡眠、HRV、訓練狀態，也有能修改活動、上傳和排程課表、記錄體重以及刪除資料的工具。[5] 它建立在非官方的 `python-garminconnect` 函式庫上，登入方式和 Garmin App 一樣，不是透過 Garmin 的開發者計畫。[5][6]

在任何設定步驟之前，逐字顯示這段警告：

> **選擇這個選項之前。** 這是非官方、由社群製作的工具。Garmin 沒有製作它，也不支援它。
> - 你要用真正的 Garmin email 和密碼，在自己的終端機視窗裡登入一次。絕對不要打進對話裡。
> - 它會在你的電腦上存一個登入 token，有效期大約 6 個月。任何拿到那個資料夾的人，都能讀取和修改你的 Garmin 帳號。
> - 預設情況下，它也能修改你帳號裡的東西：編輯或刪除活動、上傳或排程課表。我們只會開啟唯讀的工具。
> - Garmin 以前就封鎖過這類工具。2026 年 3 月 Garmin 的登入方式改變讓它們失效，好幾個月都修得斷斷續續，其中一個登入函式庫也已經被棄置。它隨時可能停止運作。[6][7][8]
> - 它可能違反 Garmin 的使用條款。使用風險由你自行承擔。
> - 比較安全的選擇是 Garmin 自己的 Personal API 金鑰，完全不會用到你的密碼。
>
> 如果你還是想繼續，請輸入「我了解」。

如果使用者決定繼續：
- 只能在跑得了本機伺服器的桌面版 AI 上（Claude Desktop 或 Claude Code）。在網頁版或手機版 Claude 上都不能用。不要把它架上網，也不要開公開通道連到它：那等於把 Garmin 登入放上網路。Duet 或雲端定期回顧請用下方的中繼。
- 使用者在自己的終端機執行登入指令：`uvx --python 3.12 --from git+https://github.com/Taxuspt/garmin_mcp garmin-mcp-auth`。它會問 email、密碼，有設定的話還有兩步驟驗證碼。AI 完全看不到這些。[5] 我們在 Mac 上測試時（2026 年 12 月 15 日），前幾次登入被 Garmin 以「429」拒絕（這個網路位址的請求太多），之後工具的備用路徑成功了。告訴使用者第一次遇到 429 是正常的；如果每次都失敗，等一小時再試，不要一直重試。
- 用 `GARMIN_ENABLED_TOOLS` 設定（允許清單）只開啟唯讀工具。技能使用的唯讀清單：`get_activities, get_activities_by_date, get_activity, get_activity_splits, get_body_battery, get_daily_steps, get_heart_rates_summary, get_hrv_data, get_sleep_data, get_sleep_summary, get_stats, get_stress_summary, get_training_readiness, get_training_status, get_user_summary, get_unit_system, get_heart_rate_zones`。這是伺服器的 `minimal` 設定檔，拿掉了個人檔案和姓名的工具，所以教練永遠讀不到使用者的名字。[5]
- 用 `scripts/add_mcp_server.py` 把伺服器加進 Claude Desktop，不要手動改。Claude Desktop 的設定檔也存著 App 自己的設定，而且我們測試時「Edit Config」選單根本沒出現。請使用者先結束 Claude Desktop，再在終端機執行 `python3 scripts/add_mcp_server.py --preset garmin-readonly`（可以先加 `--dry-run` 看會改什麼）。它會建立有時間戳記的備份，只加入唯讀的 `garmin` 項目，不會覆蓋已經存在的項目，macOS 和 Windows 都能用。然後重新打開 Claude Desktop，確認工具選單裡有 `garmin`，共 17 個工具，全部以 `get_` 開頭。
- 中斷連線：從 AI App 的 MCP 設定移除 `garmin` 項目，再刪掉存下來的登入檔：`rm -rf ~/.garminconnect ~/.garminconnect_base64`。[5]
- 依活動的 `type` 欄位對應，不要看名稱（名稱是自由文字，常常是使用者的語言）。距離的單位是公尺、時間是秒；換算成使用者的單位。睡眠或每日工具回傳空的 `{}`，代表沒有記錄或沒有同步，絕不是 0 小時。
- 壞掉的時候，不要陪使用者除錯 Garmin 的登入。改用截圖或手動紀錄，並直接說明。

### Duet 用的 Garmin 中繼（建議有 Garmin 的 Duet 使用者使用）

Duet 和雲端排程任務跑在 Anthropic 的電腦上，所以連不到使用者電腦上的 Garmin 伺服器。中繼可以補上這個缺口，而且不會把任何東西暴露在網路上：

1. **Claude Desktop 讀 Garmin、寫入紀錄頁。** 練完之後，使用者在 Claude Desktop 執行 `assets/garmin-sync-prompt.md`（說「把我的 Garmin 同步到健身紀錄頁」，或設成每天晚上的 Desktop 排程任務）。它透過本機唯讀的 `garmin` 伺服器讀取最新的活動，把 `type`、`minutes`、`distance`、`avg_hr` 和 `max_hr` 合併進紀錄頁儲存資料裡的 `logs/<date>.cardio`，並標上 `source: "device"`。
2. **Duet 讀紀錄頁。** 定期回顧（`assets/checkin-prompt.md`，`checkins.platform: "claude_duet"`）照常讀取紀錄，就會看到有氧數字。Duet 完全不需要 Garmin 的存取權限。

同步提示詞強制執行的規則，填寫時不能放寬：

- **只合併，絕不覆蓋。** 它只補上缺少的有氧欄位，絕不取代任何數值，也不碰組數、備註或回顧欄位，所以使用者記完重訓後再同步，也不會把紀錄洗掉。
- 只處理有氧。肌力訓練活動會跳過，因為使用者在紀錄頁記錄那些組。
- 不存名稱、地點或 GPS：只有活動類型和數字。

要告訴使用者的事：

- 需要他的電腦和 Claude Desktop，並開啟 Garmin 伺服器和 Claude artifacts 連接器。使用本機伺服器的 Desktop 排程任務，只有在電腦醒著、App 開著時才會執行，所以同步會往回看 3 天補齊。
- 錯過一次同步，定期回顧照樣會跑，只是那天沒有有氧數字。
- 先設定好 Garmin 伺服器（上方的進階 B 唯讀預設，或給進階 A Personal API 金鑰用的本機伺服器）。

存成 `devices: ["garmin"]`、`data_path: "community_mcp"`。2026 年 12 月 15 日用唯讀的 `garmin_mcp` 預設和一個虛構的測試紀錄頁完整測試過。

### 一定可行

- **截圖：** 使用者分享 Garmin Connect 的活動或睡眠畫面。讀出數字，存檔前先跟他確認一次。
- **匯出檔：** Garmin 讓使用者在網頁版 Garmin Connect 下載單一活動檔，或申請匯出整個帳號的資料。只用來建立一次性的基準。

---

## Apple Watch 和 Apple 健康

Apple 健康的資料存在 iPhone 上。Apple 沒有雲端 API，所以任何即時連結都必須來自手機上的 App。

### 最簡單：Claude 本身的 Apple 健康連結（只限 iPhone）

- **Claude：** Claude iPhone App 可以在對話中讀取 Apple 健康。Beta 版，只限美國，Pro、Max 或 Ultra 方案。使用者在 App 裡問健身問題時，iOS 會顯示標準的權限畫面，讓他選要分享哪些資料（活動、體能訓練、心率和 HRV、身體測量、睡眠等）。關閉方式：iPhone「設定」→「健康」→「資料取用權限與裝置」→ Claude。[9][10] 官方沒有說明排程的定期回顧能不能讀 Apple 健康，依賴它之前先測試。

告訴使用者：AI 只有在他使用 App 或定期回顧執行時才會讀資料，而且他隨時可以在 iPhone 設定裡移除權限。

### 中間路徑：會推送資料的付費 iPhone App

Health Auto Export 這類 App 可以定時把 Apple 健康的資料送到 AI 讀得到的檔案或伺服器。要付費也要設定。只有在使用者要求自動同步、而他所在的國家又不能用內建連結時才提。[3]

### 匯出檔

在 iPhone 上：打開「健康」App，點大頭貼，再點「輸出所有健康資料」。它會產生一個很大的 XML 檔。[11] 這是一次性的副本，長期使用者的檔案常常非常大，所以只用來建立基準，而且只在能用程式讀大檔案的 AI 上用（例如有程式執行功能的 Claude）。之後請使用者把檔案刪掉。

### 一定可行

「健身」或「健康」App 摘要的截圖，或手動紀錄。

---

## Android 手機（Health Connect）

很多 Android 手錶和 App 會同步到 Health Connect，也就是 Google 存在手機上的健康資料庫。

- **Claude：** Claude Android App 可以在對話中讀取 Health Connect。Beta 版，只限美國，Pro、Max 或 Ultra 方案，Android 14 以上，工作資料夾不能用。它只讀，絕不寫入。關閉方式：設定 → 應用程式 → Health Connect → 應用程式權限 → Claude。[12]
- 這類使用者存成 `devices: ["health_connect"]`，除非他的手錶是列出的品牌（Pixel Watch 是 `fitbit`，Garmin 是 `garmin`）。Claude 連結用 `data_path: "builtin_health"`，讀取 Health Connect 的目錄連接器用 `"connector"`。

---

## Whoop

### 最簡單：AI 目錄裡的連接器

Claude 目錄裡的第三方連接器透過 Whoop 官方登入支援 Whoop。搜尋「Whoop」，把找到的列出來。第三方規則同上。

### 進階：Whoop 官方 API

Whoop 有公開的開發者平台。任何有 Whoop 帳號的人都可以登入開發者後台建立 App。[13] 存取用標準登入流程（OAuth），資料唯讀：恢復（包括 HRV 和靜止心率）、睡眠、每日負荷、訓練和身體測量。[14] 有以它為基礎的社群 MCP 伺服器，但需要使用者自己建立開發者 App，所以只適合技術型使用者。

中斷連線：移除連接器或伺服器，並在 Whoop 帳號撤銷該 App。

### 一定可行

Whoop 恢復和負荷畫面的截圖，或手動紀錄。

---

## Oura

### 最簡單：AI 目錄裡的連接器

第三方連接器透過 Oura 官方登入支援 Oura。搜尋「Oura」，把找到的列出來。

### 進階：Oura 官方 API

Oura 的 API（第 2 版）現在使用標準登入流程（OAuth）。它的文件把舊的個人存取 token 標為已淘汰，所以要求個人 token 的社群伺服器可能會失效。[15] 優先用連接器。

中斷連線：移除連接器，並在 Oura 帳號設定裡撤銷存取。

### 一定可行

Oura 睡眠和準備度畫面的截圖，或手動紀錄。

---

## Fitbit 和 Pixel Watch

2026 年的大改變：舊的 Fitbit Web API 在 2026 年 11 月 2 日關閉。取代它的是 Google Health API，而它所有的資料範圍都需要 Google 的隱私與安全審查，所以自架的小伺服器不切實際。[16] Fitbit App 本身也在 2026 年 5 月改名為 Google Health App，使用者必須用 Google 帳號。[17][18]

要告訴使用者的事：
- **任何使用舊 Fitbit API 的工具或 MCP 伺服器都已經不能用了。** 不要推薦。
- **Android：** 在 Google Health App 開啟同步到 Health Connect，有的話再用 AI 的 Health Connect 連結（Claude，美國）。保留 `devices: ["fitbit"]`，設 `data_path: "builtin_health"`。
- **iPhone：** 如果 Google Health App 會同步到他手機上的 Apple 健康，就適用上面的 Apple 健康路徑。
- **連接器：** 有些第三方連接器把「Google Health」列為資料來源。搜尋目錄。
- 其他情況用截圖或手動紀錄。

Google 自己的 Health Coach（在 Google Health App 裡，付費 Premium）是另一個產品，不會接進這個技能。

---

## 手動紀錄（沒有裝置）

這是完整的選項，不是備案。紀錄頁可以記錄組數、次數、RPE、體重、有氧分鐘數、精神、睡眠時數和備註。直接告訴使用者：「不需要手錶。如果之後想在回顧裡看到心率或睡眠，打在備註裡或傳截圖就可以。」

---

## 資料來源

2026-12-15 確認。廠商指南有特別標示，因為它們在賣競爭產品。

1. Garmin, Personal API key: https://developer.garmin.com/gc-developer-program/personal/personal-api/
2. Garmin Rumors, "Garmin Revamps Its Connect Developer API With Personal, Starter, and Enterprise Access" (21 Oct 2026): https://garminrumors.com/garmin-connect-developer-program-personal-starter-enterprise/
3. athletedata, "Best Fitness MCP Servers (2026)"（廠商指南）: https://www.athletedata.health/guides/best-fitness-mcp-servers
4. Shape, "How to Use the Garmin Personal API with Claude and ChatGPT"（廠商指南）: https://shapecalendar.com/guides/garmin-personal-api
5. garmin_mcp README and source, commit 8358db9 (8 Dec 2026): https://github.com/Taxuspt/garmin_mcp
6. python-garminconnect issue 332, Garmin login failures from March 2026: https://github.com/cyberjunky/python-garminconnect/issues/332
7. Garth documentation (deprecated after Garmin's sign-in change): https://garth.readthedocs.io/
8. Garmin forums, "TLS fingerprinting blocks third-party clients": https://forums.garmin.com/apps-software/mobile-apps-web/f/garmin-connect-web/433892/tls-fingerprinting-blocks-third-party-clients/2031296
9. Claude Help Center, Use Claude with iOS apps: https://support.claude.com/en/articles/11869619-use-claude-with-ios-apps
10. MacRumors, "Claude AI iPhone App Can Now Connect to Apple Health in the US" (22 Jan 2026): https://www.macrumors.com/2026/01/22/claude-ai-adds-apple-health-connectivity/
11. Apple, iPhone User Guide, share health data: https://support.apple.com/en-asia/guide/iphone/iph27f6325b2/14.0/ios
12. Claude Help Center, Use Claude with Android apps: https://support.claude.com/en/articles/11869629-use-claude-with-android-apps
13. Whoop Developer Platform, Getting started: https://developer.whoop.com/docs/developing/getting-started
14. Whoop API reference: https://developer.whoop.com/api/
15. Oura API, Authentication: https://cloud.ouraring.com/docs/authentication
16. Google, About the Google Health API: https://developers.google.com/health/about
17. Fitbit Community, "Introducing the next phase of the Fitbit Web API": https://community.fitbit.com/t5/Web-API-Development/Introducing-the-next-phase-of-the-Fitbit-Web-API/m-p/5830905
18. Google, "Introducing the Google Health app": https://blog.google/products-and-platforms/products/google-health/google-health-app/
