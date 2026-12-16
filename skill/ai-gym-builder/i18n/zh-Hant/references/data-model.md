# 資料格式

每一種紀錄頁形式（Claude artifact，或 Claude Code、Claude Desktop 裡的 HTML 檔）都讀寫同樣兩種 JSON 格式：

1. **課表（plan）**：使用者是誰、練什麼、教練遵守的規則。一筆紀錄。
2. **每日紀錄（logs）**：使用者實際做了什麼，每個日期一筆。

定期回顧會讀這兩者、修改課表，並把回顧結果寫回紀錄。因為每種畫面都共用這個格式，定期回顧的提示詞在每個 AI 上都一樣運作。

每次修改後都要執行 `python3 scripts/validate_plan.py <plan.json> [--logs <logs.json>]`。沒通過的課表不能存檔，也不能給使用者看。

JSON 的鍵和允許值一律維持英文，下表只翻譯說明。

## 基本規則

- 日期用 ISO 格式 `YYYY-MM-DD`。時間用 ISO 格式 `YYYY-MM-DDTHH:MM`，使用者當地時間。
- 重量和距離用 `profile.units` 的單位。同一份課表裡絕不混用單位。
- 啞鈴重量是**單邊（每顆）重量**。器械和滑輪的重量是機器上的**配重片格數**。每個動作的 `load_type` 說明是哪一種，紀錄頁的輸入欄位也會跟著標示。
- 動作 `id` 用小寫加底線（`bench_press`）。同一個 id 在任何地方都代表同一個動作：課、避開清單、替代動作、修改紀錄、每日紀錄。
- 不收個人識別資料。`profile.nickname` 可不填，是使用者想被稱呼的名字。絕不儲存全名、生日、地址、email 或任何帳號密碼。
- 沒有營養欄位。熱量、蛋白質、三大營養素、菜單和補充品不在第一版範圍內，驗證程式會擋掉。
- 允許額外的鍵（驗證程式會警告，但不會失敗），讓紀錄頁可以存畫面狀態而不破壞格式。加上 `x_` 前綴讓意思清楚。

## 1. 課表

最上層：

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `schema_version` | 整數 | 是 | 目前一律是 `1` |
| `kind` | `"plan"` | 是 | 讓工具分辨課表和紀錄檔 |
| `updated` | 日期 | 是 | 教練或使用者最後修改課表的日期 |
| `profile` | 物件 | 是 | 使用者是誰（見下方） |
| `block` | 物件 | 是 | 目前訓練週期的日期 |
| `weekly_layout` | 物件 | 是 | 每個星期幾排哪一課 |
| `sessions` | 物件 | 是 | 課 id 對應到課，每課有自己的動作 |
| `progression` | 物件 | 是 | 重量怎麼往上加，以及減量設定 |
| `changes` | 陣列 | 是 | 每次修改的日期清單，最新的在最後 |
| `checkins` | 物件 | 是 | 教練何時、如何回顧紀錄 |

### profile

| 鍵 | 型別 | 必填 | 允許值 / 說明 |
|---|---|---|---|
| `nickname` | 字串 | 否 | 怎麼稱呼使用者。不是全名 |
| `age_range` | 字串 | 是 | `18-24`、`25-34`、`35-44`、`45-54`、`55-64`、`65+`。絕不儲存未滿 18 歲：課表產生之前技能就會停止 |
| `units` | 物件 | 是 | `{"weight": "kg" 或 "lb", "distance": "km" 或 "mi"}` |
| `language` | 字串 | 否 | 紀錄頁和教練訊息的語言：`en`、`zh-Hant`（繁體中文）、`zh-Hans`（简体中文）。沒填就是 `en` |
| `goal` | 物件 | 是 | `type`：`muscle`、`strength`、`fat_loss`、`fitness` 或 `lift_target`。`detail`：使用者自己的話。`why`：一句話說明為什麼重要。`target`（可不填）：`{"exercise": id, "value": 數字, "by": 日期}` |
| `training_age` | 字串 | 是 | `none`、`under_1`、`1_to_3`、`3_plus` |
| `knows_rpe` | 布林 | 是 | 如果是 false，紀錄頁會在輸入欄上方顯示一行 RPE 說明 |
| `injuries` | 陣列 | 是 | 沒有就是空陣列。見下方 |
| `gym` | 物件 | 否 | `{"type": "commercial"、"home" 或 "hotel", "missing": [器材]}` |
| `other_training` | 陣列 | 否 | 例如 `[{"type": "run", "day": "sun", "note": "輕鬆跑 5 公里"}]` |
| `devices` | 陣列 | 是 | `apple_watch`、`garmin`、`whoop`、`oura`、`fitbit`、`health_connect`、`other` 中的任何幾個。`health_connect` 是資料同步到 Health Connect、又不屬於上列品牌的 Android 手機或手錶。沒有就是空陣列 |
| `data_path` | 字串 | 是 | `builtin_health`（Claude 本身的 Apple 健康或 Health Connect 連結）、`connector`（AI 目錄裡的連接器）、`community_mcp`、`export`、`screenshot` 或 `manual`。見 `references/devices.md` |

#### injuries[]

每個傷病決定避開清單、替代動作、停止訊號，以及「今天」頁面的每日狀況檢查。

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `area` | 字串 | 是 | 身體部位 id，例如 `left_shoulder`、`lower_back`、`right_knee` |
| `label` | 字串 | 是 | 畫面上的白話名稱，例如「左肩」 |
| `history` | 字串 | 是 | 發生了什麼，用使用者自己的話 |
| `status` | 字串 | 是 | `healed`、`managing` 或 `active` |
| `professional_advice` | 字串 | 否 | 醫師或物理治療師說要避免的事（如果有） |
| `avoid` | id 陣列 | 是 | 絕不能出現在任何一課的動作 |
| `swaps` | 陣列 | 是 | `{"from": id, "to": id, "when": "sore"、"stiff" 或 "always"}`。`when` 對應每日狀況檢查 |
| `stop_signs` | 字串陣列 | 是 | 出現就要停止訓練並求助的症狀 |
| `daily_check` | 布林 | 是 | 如果是 true，「今天」頁面會針對這個部位問「沒事 / 僵硬 / 痠痛」 |

### block

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `name` | 字串 | 是 | 例如「第 1 週期：基礎肌力」 |
| `start` | 日期 | 是 | 一個星期一 |
| `end` | 日期 | 是 | 週期的最後一天 |
| `weeks` | 整數 | 是 | 4 到 8。必須和 `start` 到 `end` 相符 |
| `deload_weeks` | 整數陣列 | 是 | 第幾週（1 = 第一週）。短週期可以是空的 |
| `test_weeks` | 陣列 | 是 | `{"week": n, "exercises": [ids], "note": "..."}`。沒有測試就是空的 |

### weekly_layout

鍵是 `mon` 到 `sun`。每個值是 `sessions` 裡的一個課 id，休息日是 `null`。七個鍵都要有。

### sessions

鍵是簡短的課 id（`A`、`B`、`run`）。每一課：

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `name` | 字串 | 是 | 例如「上肢 A」 |
| `color` | 字串 | 是 | 槓片顏色：`red`、`blue`、`yellow`、`green`、`white`、`black` |
| `focus` | 陣列 | 否 | 身體部位，例如 `["chest", "back"]`。部位分化時使用 |
| `exercises` | 陣列 | 是 | 依照做的順序。只有有氧的日子可以是空的 |
| `cardio` | 物件 | 否 | `{"type": "bike", "minutes": 15, "intensity": "easy", "note": "..."}` |

#### exercises[]

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `id` | 字串 | 是 | 在同一課裡不重複 |
| `name` | 字串 | 是 | 顯示名稱，中文使用者用中文（`programming.md` 動作庫有建議名稱） |
| `primary_muscle` | 字串 | 是 | 下方肌群之一 |
| `secondary_muscles` | 陣列 | 否 | 也有用到的肌群。每組各算半組 |
| `equipment` | 字串 | 是 | `barbell`、`dumbbell`、`machine`、`cable`、`bodyweight`、`kettlebell`、`other` |
| `load_type` | 字串 | 是 | `total`（槓鈴、壺鈴）、`per_dumbbell`、`stack`、`bodyweight_plus`（雙槓撐體、引體向上的額外負重） |
| `sets` | 整數 | 是 | 正式組，1 到 6 |
| `rep_min`、`rep_max` | 整數 | 是 | 次數範圍，`rep_min` 不大於 `rep_max`。計時動作用秒數，並設 `timed: true` |
| `timed` | 布林 | 否 | 次數是秒數時為 true |
| `target_rpe` | 數字 | 是 | 5 到 10，可以用 .5 |
| `rest_sec` | 整數 | 是 | 30 到 420 |
| `weight` | 數字或 null | 是 | 目前的訓練重量。第一次訓練設定之前是 `null` |
| `step` | 數字 | 是 | 教練會用的最小加重。必須在下方上限之內 |
| `cue` | 字串 | 是 | 一句健身房現場的短提示 |
| `main_lift` | 布林 | 否 | 紀錄頁會為這個動作畫出上好槓片的槓鈴 |

肌群：`chest`、`back`、`shoulders`、`biceps`、`triceps`、`forearms`、`quads`、`hamstrings`、`glutes`、`calves`、`core`。

### progression

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `rule` | 字串 | 是 | `double_progression`（先把次數加到範圍上限，再加重量）或 `rpe_based` |
| `deload` | 物件 | 是 | `{"sets_multiplier": 0.5 到 0.8, "rpe_cap": 最多 8}`，在減量週套用 |
| `notes` | 字串 | 否 | 教練需要知道的其他事 |

### changes[]

課表的每一次修改，最新的在最後。「教練」頁面會顯示這個清單。

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `date` | 日期 | 是 | 修改的日期 |
| `by` | 字串 | 是 | `coach` 或 `user` |
| `what` | 字串 | 是 | 一行，例如「槓鈴臥推 70 → 72.5 公斤」 |
| `why` | 字串 | 是 | 一行原因。沒有原因的修改無效 |
| `exercise` | id | 否 | 結構化欄位，讓驗證程式可以檢查加重幅度 |
| `field` | 字串 | 否 | `weight`、`sets`、`rep_min`、`rep_max`、`target_rpe`、`exercise`、`layout` |
| `from`、`to` | 任意 | 否 | 舊值和新值 |

### checkins

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `platform` | 字串 | 是 | `claude_scheduled_task`、`claude_duet`、`calendar_reminder`、`none` |
| `time` | 字串 | 是 | `HH:MM` 當地時間 |
| `timezone` | 字串 | 是 | IANA 名稱，例如 `Asia/Taipei`、`Asia/Hong_Kong`、`Asia/Shanghai`。預設依序為：使用者說的時區；否則裝置或 AI 回報的時區；再不然用 `UTC`，並用白話告訴使用者，在他說出城市之前，定期回顧的時間都是 UTC |
| `timezone_source` | 字串 | 否 | `user`、`device` 或 `default`（UTC 備案）。除非是 `user`，否則時區是 `UTC` 時驗證程式會警告 |
| `when` | 字串 | 是 | `after_training_days`、`daily` 或 `weekly` |
| `weekly_summary_day` | 字串或 null | 是 | `mon` 到 `sun`，或 `null` |
| `verified_at` | 日期時間或 null | 是 | 第一次測試執行成功的時間。**只有這個欄位有值時，紀錄頁才可以寫「教練會在 HH:MM 看你的紀錄」。** |
| `last_run_at` | 日期時間或 null | 否 | 上一次定期回顧執行的時間 |
| `reminder_text` | 字串 | 否 | 提醒要傳的文字。`calendar_reminder` 只會提醒使用者，所以需要它：用 `references/scheduling.md` 的寫法（點「複製摘要」，貼給 AI）。如果沒填、沒提到「複製摘要」或「貼」，或承諾會有回顧，驗證程式會警告 |

### 驗證程式強制執行的安全上限

**避開清單。** 任何傷病 `avoid` 清單裡的動作 id，都不能出現在任何一課，也不能是替代動作的目標。

**每塊肌肉每週的有效組數。** 每塊肌肉：`weekly_layout` 裡所有課中，以它為 `primary_muscle` 的動作 `sets` 總和，加上它是次要肌群時的一半組數。超過該訓練經驗的上限就是錯誤：

| 訓練經驗 | 每塊肌肉每週最多組數 |
|---|---|
| `none`、`under_1` | 16 |
| `1_to_3` | 22 |
| `3_plus` | 26 |

課的 `focus` 清單裡的肌群（一般課表則是 `chest`、`back`、`quads` 和 `hamstrings`），如果每週少於 4 組，會發出警告，因為那很可能是寫錯了。

一次訓練裡單一肌群超過 10 組（同樣算法）也會警告。一次練超過大約 10 組，多的組數大多只是增加疲勞，教練應該把它們分到兩天。

這些上限是天花板，不是目標。`references/programming.md` 設定起始訓練量（遠低於上限），並說明教練在週期中可以怎麼加組數。

**加重幅度上限。** 動作的 `step` 和 `changes` 裡任何 `weight` 的增加，都不能超過：

| load_type | kg | lb |
|---|---|---|
| `total` | 5 | 11 |
| `per_dumbbell` | 2.5 | 5.5 |
| `stack` | 5 | 11 |
| `bodyweight_plus` | 2.5 | 5.5 |

lb 的上限是 kg 上限 x 2.2，所以標示 kg 的器材也適用 lb 的課表（2.5 kg 是 5.5 lb）。幅度用 `profile.units` 儲存，取一位小數。

減重沒有上限。`field: "sets"` 的修改一次最多加一組。

這些是驗證程式能接受的最大幅度。教練平常用比較小的：上肢槓鈴動作 2.5 kg（5 lb），啞鈴或插銷則用健身房最小的跳幅。完整表格在 `references/programming.md`。

## 2. 每日紀錄

每個日期一個物件，存成 `{date: entry}`。在 Claude 上，每一筆是以日期為鍵的獨立資料庫紀錄。在檔案裡長這樣：

```json
{
  "schema_version": 1,
  "kind": "logs",
  "logs": {
    "2027-01-04": { "...": "一筆紀錄，見下方" }
  }
}
```

### 一筆紀錄

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `date` | 日期 | 是 | 和鍵相同 |
| `session` | 字串或 null | 是 | 當天做的課 id。休息日的紀錄（只記體重）是 `null` |
| `week` | 整數 | 否 | 週期第幾週，紀錄頁會填 |
| `skipped` | 布林 | 否 | 排定的課沒做時為 true。使用者有說原因就加備註 |
| `bodyweight` | 數字或 null | 否 | 早上的體重，課表單位 |
| `injury_check` | 物件 | 否 | `{area_id: "fine"、"stiff" 或 "sore"}`，每個 `daily_check: true` 的傷病都要有 |
| `exercises` | 物件 | 否 | 動作 id 對應到 `{"sets": [...], "note": "...", "swapped_from": id 或不填}` |
| `cardio` | 物件 | 否 | `{"done": bool, "type": "...", "minutes": n, "distance": n, "avg_hr": n, "max_hr": n, "note": "...", "source": "tracker" 或 "device"}`。心率單位是每分鐘次數；`max_hr` 不能低於 `avg_hr`。`source: "device"` 表示是裝置同步寫入的數字（見 `assets/garmin-sync-prompt.md`） |
| `energy` | 整數 | 否 | 1（很累）到 5（很好） |
| `sleep_hours` | 數字 | 否 | 昨晚睡幾小時，0 到 16 |
| `notes` | 字串 | 否 | 使用者自由輸入的文字。疼痛回報會寫在這裡或動作備註 |
| `finished_at` | 日期時間或 null | 否 | 使用者點「完成」時設定 |
| `reviewed_at` | 日期時間或 null | 否 | 由定期回顧設定 |
| `coach_note` | 字串或 null | 否 | 定期回顧留下的簡短備註，會顯示在使用者的頁面上 |
| `source` | 字串 | 否 | `tracker`、`device`、`import` |

每一組：

| 鍵 | 型別 | 必填 | 說明 |
|---|---|---|---|
| `weight` | 數字或 null | 是 | 課表單位，和動作的 `load_type` 一致 |
| `reps` | 整數或 null | 是 | 做了幾下，計時動作則是秒數 |
| `rpe` | 數字或 null | 否 | 5 到 10 |
| `done` | 布林 | 是 | 使用者打勾。只有 `done` 的組會算進進度圖表 |

### 定期回顧的規則

- `reviewed_at` 只由定期回顧設定，紀錄頁絕不設定。
- 裝置同步只會合併進紀錄：它只填空的 `cardio` 欄位，絕不取代已經存在的數值、組或任何鍵（`assets/garmin-sync-prompt.md`）。
- 如果 `finished_at` 有值，而 `reviewed_at` 是空的或比 `finished_at` 早，這筆紀錄對教練來說就是「新的」。
- 紀錄裡可以有不在排定課程裡的動作（使用者可能現場換動作）。保持它的 id 不變，進度圖表才能追蹤。
- 如果同一個部位連續兩筆紀錄的 `injury_check` 都是 `sore`，或任何備註提到刺痛、麻木或停止訊號，定期回顧要先傳訊息給使用者，不能默默修改課表。

## 3. 推算的數字（不儲存）

紀錄頁和進度頁從紀錄算出這些數字，絕不寫回去：

- **估算 1RM**（每組）：`weight * (1 + reps / 30)`（Epley 公式），用 1 到 12 下的組。當天最好的是已完成組裡的最大值。
- **7 日平均體重**：最近 7 個有數值的日曆日的平均。
- **每塊肌肉每週的有效組數**：和驗證程式的算法相同，只算已完成的組。
- **出席率**：每週有 `finished_at` 的課數，除以 `weekly_layout` 排定的課數。
- **個人紀錄（PR）**：新的最佳估算 1RM，或同樣次數下的新最佳重量。
