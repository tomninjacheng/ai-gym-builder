# 平台：在每個 Claude App 裡要做什麼

這個技能只能在 Claude 上用，因為教練的核心是一個會存資料的即時紀錄頁，需要 Claude 的 artifact（在 Claude Code 和 Claude Desktop 裡，也可以是存在磁碟上的 HTML 檔）。最後確認：2026-12-15。方案、限制和國家清單經常變動。在承諾任何事之前，先確認使用者實際有哪些選項；某個功能沒有時，直接說，並改用備案。

譯註：Claude 並不是在每個地區都有正式服務（例如中國大陸）。下面寫的地區限制以官方說明為準；不確定時，請使用者看自己 App 裡實際有哪些功能。

## 第 1 步：搞清楚你在哪裡執行

設定之後的一切都取決於這一步。確認你在這次對話裡實際能做什麼，而不是這個 AI 一般能做什麼：

| 問題 | 怎麼判斷 | 如果不行 |
|---|---|---|
| 我能做一個會存資料的即時頁面嗎？ | 你有能存資料的 artifact 工具 | 在 Claude Code 或 Claude Desktop 裡，把紀錄頁存成 HTML 檔。其他情況見下面 |
| 我能執行程式嗎？ | 你有程式或 shell 工具 | 跳過所有需要 `scripts/` 的步驟；仔細對照規則來驗證 |
| 我能讀裝置資料嗎？ | 你的工具裡有健康連結或健身連接器 | 用 `devices.md` 裡的匯出、截圖或手動路徑 |
| 我能排定期回顧嗎？ | 你有排程工具，或使用者的 Claude 方案有排程任務 | 用行事曆提醒（免費方案） |

如果判斷不出來，問使用者一個簡短的問題：「你是在 Claude App、Claude Desktop 還是 Claude Code 裡用我？用手機還是電腦？」

如果你根本不是在 Claude 裡執行，就直接說：「這個教練是為 Claude 做的，因為它會做一個即時紀錄頁，讓你在上面記錄、跟教練對話。其他助理目前做不出這種頁面。」然後停下來。不要改用試算表或純文字紀錄。

在這次對話裡實際用過一次之前，絕不聲稱某個功能可以用。

## 第 2 步：選擇要做什麼

| Claude App | 紀錄頁 | 裝置資料 | 定期回顧（`checkins.platform`） | 主要限制 |
|---|---|---|---|---|
| Claude App（網頁、桌面、手機） | 會存資料的 live artifact，所有畫面 | 內建 Apple 健康（iPhone）或 Health Connect（Android）連結，只限美國和付費方案（`builtin_health`）；目錄和自訂連接器（`connector`） | `claude_scheduled_task` 或 `claude_duet` | 排程任務需要付費方案。免費方案：一個自訂連接器 |
| Claude Desktop 或 Claude Code | Artifact，或存在磁碟上的 HTML 檔 | 以上全部，加上本機 MCP 伺服器（Garmin 進階選項，以及把資料送給 Duet 的 Garmin 中繼） | `claude_scheduled_task` | 使用電腦上資料夾的任務，只在電腦醒著時執行 |

## Claude

### 紀錄頁
做完整的 artifact。課表存成一筆紀錄，每天的紀錄各自一筆，以日期為鍵（見 `data-model.md`）。宣告 artifact 的存資料（db）功能，並設定只有擁有者能讀寫，這樣使用者分享連結給任何人，對方都看不到也改不了他的紀錄：`{"db": {"rules": [{"path": "plan", "read": "owner", "write": "owner"}, {"path": "logs", "read": "owner", "write": "owner"}]}}`。先發布頁面，再宣告。然後把課表存成 `plan/current` 這筆紀錄，因為頁面自己絕不會寫入初始資料。如果這次對話不能用儲存空間，就改用 HTML 檔，並告訴使用者他的資料存在哪裡。

### 裝置資料
- **Apple 健康（iPhone）和 Health Connect（Android）：** 內建在 Claude 手機 App 裡。Beta 版，只限美國，Pro、Max 或 Ultra 方案。唯讀。存成 `data_path: "builtin_health"`，`devices` 放 `apple_watch` 或 `health_connect`（或手錶品牌）。[1][2] 官方沒有說明排程任務能不能用，所以在告訴使用者教練會看到之前，先用一次真正的定期回顧測試。
- **目錄連接器：** 在連接器目錄搜尋使用者的裝置。遠端連接器在所有 Claude App 裡都能用，包括手機，因為它們是從 Anthropic 那端連線的。[3]
- **自訂連接器（遠端 MCP）：** 所有方案都能用，但免費帳號只能有一個。[3]
- **本機 MCP 伺服器**（Garmin 進階選項）只能在 Claude Desktop、Claude Code 或本機 Cowork 對話裡用。網頁、手機或雲端對話都不行。[3]

### 定期回顧
- **Claude 排程任務（預設）。** 所有付費方案都有（Pro、Max、Ultra、Team、Enterprise）。可以在對話裡或在 claude.ai/scheduled-task 建立。沒有綁資料夾的任務在雲端執行，電腦睡著或 App 關著也會跑。使用電腦上資料夾，或開了「Require this computer」的任務，只有在電腦醒著、Claude Desktop 開著時才會執行。[4] 教練的任務不要綁資料夾，讓它在雲端跑。
  - 每次執行都從頭開始，所以任務提示詞必須包含一切：完整使用 `assets/checkin-prompt.md`。[4]
  - 設成「Always ask」的連接器，可能讓執行卡住或跳過那個工具。請使用者在任務裡允許紀錄頁和裝置工具。[4]
- **Claude Duet（選項）。** Anthropic 的主動式 agent。2026 年 12 月 10 日起結束研究預覽、不用排候補，開放給 150 多個國家的 Pro、Max、Ultra 和 Team 方案；歐洲經濟區、英國和瑞士列為下一批。它在自己的雲端電腦上執行，支援 iOS、Android、Mac 和網頁。[5][6] 已經在用 Duet 的使用者可以選它。第一版仍以排程任務為主。Duet 在雲端執行，連不到本機 MCP 伺服器，所以有 Garmin 的 Duet 使用者要用 Garmin 中繼：Claude Desktop 執行 `assets/garmin-sync-prompt.md`，把有氧數字合併進紀錄頁，Duet 再從那裡讀（見 `devices.md`）。不用公開通道，也不用架伺服器。
- **免費方案：** 沒有排程任務。用行事曆提醒。

## 免費方案：行事曆提醒（`calendar_reminder`）

一定可以用，也是免費方案唯一的選項，因為免費方案沒有排程任務。在定期回顧的時間加一個重複的行事曆活動，文字是：「教練回顧：打開 Claude，貼上紀錄頁的複製摘要，請它幫你回顧。」紀錄頁的「複製摘要」按鈕會產生一小段文字讓使用者貼上。在紀錄頁上誠實標示：回顧是在使用者貼上時才發生，不是自動的。

## 定期回顧的誠實規則

只有在 `checkins.verified_at` 有值時，紀錄頁才可以寫「教練會在 HH:MM 看你的紀錄」。設定方式：

1. 在使用者的平台上建立排程。
2. 立刻執行一次（多數平台有「立即執行」；沒有的話，就排一個幾分鐘後的測試）。
3. 確認這次執行讀到了紀錄並寫下回顧（檢查測試紀錄的 `reviewed_at`；行事曆提醒則確認提醒有送到，而且貼上的摘要有被回顧）。
4. 這時才把 `verified_at` 設成那次執行的時間。

任何一步失敗，就保持 `verified_at: null`，把 `platform` 設成 `calendar_reminder`，並告訴使用者哪裡沒成功。

## 資料來源

2026-12-15 確認。

1. Claude Help Center, Use Claude with iOS apps: https://support.claude.com/en/articles/11869619-use-claude-with-ios-apps
2. Claude Help Center, Use Claude with Android apps: https://support.claude.com/en/articles/11869629-use-claude-with-android-apps
3. Claude Help Center, Get started with custom connectors using remote MCP: https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
4. Claude docs, Scheduled tasks: https://claude.com/docs/cowork/scheduled-tasks
5. 9to5Mac, "Claude Duet drops waitlist, expands to more than 150 countries" (10 Dec 2026): https://9to5mac.com/2026/12/10/claude-duet-drops-waitlist-expands-to-more-than-150-countries
6. Digital Trends, "Claude Duet is out of research preview and open to anyone on a paid plan in 150 countries": https://digitaltrends.com/computing/claude-duet-is-out-of-research-preview-and-open-to-anyone-on-a-paid-plan-in-150-countries
