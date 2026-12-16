# 数据格式

每一种记录页形式（Claude artifact，或 Claude Code、Claude Desktop 里的 HTML 文件）都读写同样两种 JSON 格式：

1. **训练计划（plan）**：用户是谁、练什么、教练遵守的规则。一笔记录。
2. **每日记录（logs）**：用户实际做了什么，每个日期一笔。

定期回顾会读这两者、修改训练计划，并把回顾结果写回记录。因为每种页面都共用这个格式，定期回顾的提示词在每个 AI 上都一样运作。

每次修改后都要运行 `python3 scripts/validate_plan.py <plan.json> [--logs <logs.json>]`。没通过的训练计划不能保存，也不能给用户看。

JSON 的键和允许值一律维持英文，下表只翻译说明。

## 基本规则

- 日期用 ISO 格式 `YYYY-MM-DD`。时间用 ISO 格式 `YYYY-MM-DDTHH:MM`，用户当地时间。
- 重量和距离用 `profile.units` 的单位。同一份训练计划里绝不混用单位。
- 哑铃重量是**单边（每只）重量**。器械和绳索的重量是机器上的**配重片格数**。每个动作的 `load_type` 说明是哪一种，记录页的输入字段也会跟着标示。
- 动作 `id` 用小写加底线（`bench_press`）。同一个 id 在任何地方都代表同一个动作：课、避开清单、替代动作、修改记录、每日记录。
- 不收个人身份信息。`profile.nickname` 可不填，是用户想被称呼的名字。绝不保存全名、生日、地址、email 或任何账号密码。
- 没有营养字段。热量、蛋白质、三大营养素、菜单和补充品不在第一版范围内，验证程序会挡掉。
- 允许额外的键（验证程序会警告，但不会失败），让记录页可以存页面状态而不破坏格式。加上 `x_` 前缀让意思清楚。

## 1. 训练计划

最上层：

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `schema_version` | 整数 | 是 | 目前一律是 `1` |
| `kind` | `"plan"` | 是 | 让工具分辨训练计划和记录档 |
| `updated` | 日期 | 是 | 教练或用户最后修改训练计划的日期 |
| `profile` | 对象 | 是 | 用户是谁（见下方） |
| `block` | 对象 | 是 | 目前训练周期的日期 |
| `weekly_layout` | 对象 | 是 | 每个星期几排哪一课 |
| `sessions` | 对象 | 是 | 课 id 对应到课，每课有自己的动作 |
| `progression` | 对象 | 是 | 重量怎么往上加，以及减量设置 |
| `changes` | 数组 | 是 | 每次修改的日期清单，最新的在最后 |
| `checkins` | 对象 | 是 | 教练何时、如何回顾记录 |

### profile

| 键 | 类型 | 必填 | 允许值 / 说明 |
|---|---|---|---|
| `nickname` | 字符串 | 否 | 怎么称呼用户。不是全名 |
| `age_range` | 字符串 | 是 | `18-24`、`25-34`、`35-44`、`45-54`、`55-64`、`65+`。绝不保存未满 18 岁：训练计划产生之前技能就会停止 |
| `units` | 对象 | 是 | `{"weight": "kg" 或 "lb", "distance": "km" 或 "mi"}` |
| `language` | 字符串 | 否 | 记录页和教练消息的语言：`en`、`zh-Hans`（繁体中文）、`zh-Hans`（简体中文）。没填就是 `en` |
| `goal` | 对象 | 是 | `type`：`muscle`、`strength`、`fat_loss`、`fitness` 或 `lift_target`。`detail`：用户自己的话。`why`：一句话说明为什么重要。`target`（可不填）：`{"exercise": id, "value": 数字, "by": 日期}` |
| `training_age` | 字符串 | 是 | `none`、`under_1`、`1_to_3`、`3_plus` |
| `knows_rpe` | 布尔 | 是 | 如果是 false，记录页会在输入栏上方显示一行 RPE 说明 |
| `injuries` | 数组 | 是 | 没有就是空数组。见下方 |
| `gym` | 对象 | 否 | `{"type": "commercial"、"home" 或 "hotel", "missing": [器材]}` |
| `other_training` | 数组 | 否 | 例如 `[{"type": "run", "day": "sun", "note": "轻松跑 5 公里"}]` |
| `devices` | 数组 | 是 | `apple_watch`、`garmin`、`whoop`、`oura`、`fitbit`、`health_connect`、`other` 中的任何几个。`health_connect` 是数据同步到 Health Connect、又不属于上列品牌的 Android 手机或手表。没有就是空数组 |
| `data_path` | 字符串 | 是 | `builtin_health`（Claude 本身的 Apple 健康或 Health Connect 链接）、`connector`（AI 目录里的连接器）、`community_mcp`、`export`、`screenshot` 或 `manual`。见 `references/devices.md` |

#### injuries[]

每个伤病决定避开清单、替代动作、停止信号，以及「今天」页面的每日状况检查。

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `area` | 字符串 | 是 | 身体部位 id，例如 `left_shoulder`、`lower_back`、`right_knee` |
| `label` | 字符串 | 是 | 页面上的白话名称，例如「左肩」 |
| `history` | 字符串 | 是 | 发生了什么，用用户自己的话 |
| `status` | 字符串 | 是 | `healed`、`managing` 或 `active` |
| `professional_advice` | 字符串 | 否 | 医生或物理治疗师说要避免的事（如果有） |
| `avoid` | id 数组 | 是 | 绝不能出现在任何一课的动作 |
| `swaps` | 数组 | 是 | `{"from": id, "to": id, "when": "sore"、"stiff" 或 "always"}`。`when` 对应每日状况检查 |
| `stop_signs` | 字符串数组 | 是 | 出现就要停止训练并求助的症状 |
| `daily_check` | 布尔 | 是 | 如果是 true，「今天」页面会针对这个部位问「没事 / 僵硬 / 酸痛」 |

### block

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | 字符串 | 是 | 例如「第 1 周期：基础力量」 |
| `start` | 日期 | 是 | 一个星期一 |
| `end` | 日期 | 是 | 周期的最后一天 |
| `weeks` | 整数 | 是 | 4 到 8。必须和 `start` 到 `end` 相符 |
| `deload_weeks` | 整数数组 | 是 | 第几周（1 = 第一周）。短周期可以是空的 |
| `test_weeks` | 数组 | 是 | `{"week": n, "exercises": [ids], "note": "..."}`。没有测试就是空的 |

### weekly_layout

键是 `mon` 到 `sun`。每个值是 `sessions` 里的一个课 id，休息日是 `null`。七个键都要有。

### sessions

键是简短的课 id（`A`、`B`、`run`）。每一课：

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `name` | 字符串 | 是 | 例如「上肢 A」 |
| `color` | 字符串 | 是 | 杠铃片颜色：`red`、`blue`、`yellow`、`green`、`white`、`black` |
| `focus` | 数组 | 否 | 身体部位，例如 `["chest", "back"]`。部位分化时使用 |
| `exercises` | 数组 | 是 | 依照做的顺序。只有有氧的日子可以是空的 |
| `cardio` | 对象 | 否 | `{"type": "bike", "minutes": 15, "intensity": "easy", "note": "..."}` |

#### exercises[]

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `id` | 字符串 | 是 | 在同一课里不重复 |
| `name` | 字符串 | 是 | 显示名称，中文用户用中文（`programming.md` 动作库有建议名称） |
| `primary_muscle` | 字符串 | 是 | 下方肌群之一 |
| `secondary_muscles` | 数组 | 否 | 也有用到的肌群。每组各算半组 |
| `equipment` | 字符串 | 是 | `barbell`、`dumbbell`、`machine`、`cable`、`bodyweight`、`kettlebell`、`other` |
| `load_type` | 字符串 | 是 | `total`（杠铃、壶铃）、`per_dumbbell`、`stack`、`bodyweight_plus`（双杠撑体、引体向上的额外负重） |
| `sets` | 整数 | 是 | 正式组，1 到 6 |
| `rep_min`、`rep_max` | 整数 | 是 | 次数范围，`rep_min` 不大于 `rep_max`。计时动作用秒数，并设 `timed: true` |
| `timed` | 布尔 | 否 | 次数是秒数时为 true |
| `target_rpe` | 数字 | 是 | 5 到 10，可以用 .5 |
| `rest_sec` | 整数 | 是 | 30 到 420 |
| `weight` | 数字或 null | 是 | 目前的训练重量。第一次训练设置之前是 `null` |
| `step` | 数字 | 是 | 教练会用的最小加重。必须在下方上限之内 |
| `cue` | 字符串 | 是 | 一句健身房现场的短提示 |
| `main_lift` | 布尔 | 否 | 记录页会为这个动作画出上好杠铃片的杠铃 |

肌群：`chest`、`back`、`shoulders`、`biceps`、`triceps`、`forearms`、`quads`、`hamstrings`、`glutes`、`calves`、`core`。

### progression

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `rule` | 字符串 | 是 | `double_progression`（先把次数加到范围上限，再加重量）或 `rpe_based` |
| `deload` | 对象 | 是 | `{"sets_multiplier": 0.5 到 0.8, "rpe_cap": 最多 8}`，在减量周套用 |
| `notes` | 字符串 | 否 | 教练需要知道的其他事 |

### changes[]

训练计划的每一次修改，最新的在最后。「教练」页面会显示这个清单。

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `date` | 日期 | 是 | 修改的日期 |
| `by` | 字符串 | 是 | `coach` 或 `user` |
| `what` | 字符串 | 是 | 一行，例如「杠铃卧推 70 → 72.5 公斤」 |
| `why` | 字符串 | 是 | 一行原因。没有原因的修改无效 |
| `exercise` | id | 否 | 结构化字段，让验证程序可以检查加重幅度 |
| `field` | 字符串 | 否 | `weight`、`sets`、`rep_min`、`rep_max`、`target_rpe`、`exercise`、`layout` |
| `from`、`to` | 任意 | 否 | 旧值和新值 |

### checkins

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `platform` | 字符串 | 是 | `claude_scheduled_task`、`claude_duet`、`calendar_reminder`、`none` |
| `time` | 字符串 | 是 | `HH:MM` 当地时间 |
| `timezone` | 字符串 | 是 | IANA 名称，例如 `Asia/Taipei`、`Asia/Hong_Kong`、`Asia/Shanghai`。默认依序为：用户说的时区；否则设备或 AI 回报的时区；再不然用 `UTC`，并用白话告诉用户，在他说出城市之前，定期回顾的时间都是 UTC |
| `timezone_source` | 字符串 | 否 | `user`、`device` 或 `default`（UTC 备案）。除非是 `user`，否则时区是 `UTC` 时验证程序会警告 |
| `when` | 字符串 | 是 | `after_training_days`、`daily` 或 `weekly` |
| `weekly_summary_day` | 字符串或 null | 是 | `mon` 到 `sun`，或 `null` |
| `verified_at` | 日期时间或 null | 是 | 第一次测试运行成功的时间。**只有这个字段有值时，记录页才可以写「教练会在 HH:MM 看你的记录」。** |
| `last_run_at` | 日期时间或 null | 否 | 上一次定期回顾运行的时间 |
| `reminder_text` | 字符串 | 否 | 提醒要传的文本。`calendar_reminder` 只会提醒用户，所以需要它：用 `references/scheduling.md` 的写法（点「拷贝摘要」，贴给 AI）。如果没填、没提到「拷贝摘要」或「贴」，或承诺会有回顾，验证程序会警告 |

### 验证程序强制运行的安全上限

**避开清单。** 任何伤病 `avoid` 清单里的动作 id，都不能出现在任何一课，也不能是替代动作的目标。

**每块肌肉每周的有效组数。** 每块肌肉：`weekly_layout` 里所有课中，以它为 `primary_muscle` 的动作 `sets` 总和，加上它是次要肌群时的一半组数。超过该训练经验的上限就是错误：

| 训练经验 | 每块肌肉每周最多组数 |
|---|---|
| `none`、`under_1` | 16 |
| `1_to_3` | 22 |
| `3_plus` | 26 |

课的 `focus` 清单里的肌群（一般训练计划则是 `chest`、`back`、`quads` 和 `hamstrings`），如果每周少于 4 组，会发出警告，因为那很可能是写错了。

一次训练里单一肌群超过 10 组（同样算法）也会警告。一次练超过大约 10 组，多的组数大多只是增加疲劳，教练应该把它们分到两天。

这些上限是天花板，不是目标。`references/programming.md` 设置起始训练量（远低于上限），并说明教练在周期中可以怎么加组数。

**加重幅度上限。** 动作的 `step` 和 `changes` 里任何 `weight` 的增加，都不能超过：

| load_type | kg | lb |
|---|---|---|
| `total` | 5 | 11 |
| `per_dumbbell` | 2.5 | 5.5 |
| `stack` | 5 | 11 |
| `bodyweight_plus` | 2.5 | 5.5 |

lb 的上限是 kg 上限 x 2.2，所以标示 kg 的器材也适用 lb 的训练计划（2.5 kg 是 5.5 lb）。幅度用 `profile.units` 保存，取一位小数。

减重没有上限。`field: "sets"` 的修改一次最多加一组。

这些是验证程序能接受的最大幅度。教练平常用比较小的：上肢杠铃动作 2.5 kg（5 lb），哑铃或插销则用健身房最小的跳幅。完整表格在 `references/programming.md`。

## 2. 每日记录

每个日期一个对象，存成 `{date: entry}`。在 Claude 上，每一笔是以日期为键的独立数据库记录。在文件里长这样：

```json
{
  "schema_version": 1,
  "kind": "logs",
  "logs": {
    "2027-01-04": { "...": "一笔记录，见下方" }
  }
}
```

### 一笔记录

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `date` | 日期 | 是 | 和键相同 |
| `session` | 字符串或 null | 是 | 当天做的课 id。休息日的记录（只记体重）是 `null` |
| `week` | 整数 | 否 | 周期第几周，记录页会填 |
| `skipped` | 布尔 | 否 | 排定的课没做时为 true。用户有说原因就加备注 |
| `bodyweight` | 数字或 null | 否 | 早上的体重，训练计划单位 |
| `injury_check` | 对象 | 否 | `{area_id: "fine"、"stiff" 或 "sore"}`，每个 `daily_check: true` 的伤病都要有 |
| `exercises` | 对象 | 否 | 动作 id 对应到 `{"sets": [...], "note": "...", "swapped_from": id 或不填}` |
| `cardio` | 对象 | 否 | `{"done": bool, "type": "...", "minutes": n, "distance": n, "avg_hr": n, "max_hr": n, "note": "...", "source": "tracker" 或 "device"}`。心率单位是每分钟次数；`max_hr` 不能低于 `avg_hr`。`source: "device"` 表示是设备同步写入的数字（见 `assets/garmin-sync-prompt.md`） |
| `energy` | 整数 | 否 | 1（很累）到 5（很好） |
| `sleep_hours` | 数字 | 否 | 昨晚睡几小时，0 到 16 |
| `notes` | 字符串 | 否 | 用户自由输入的文本。疼痛回报会写在这里或动作备注 |
| `finished_at` | 日期时间或 null | 否 | 用户点「完成」时设置 |
| `reviewed_at` | 日期时间或 null | 否 | 由定期回顾设置 |
| `coach_note` | 字符串或 null | 否 | 定期回顾留下的简短备注，会显示在用户的页面上 |
| `source` | 字符串 | 否 | `tracker`、`device`、`import` |

每一组：

| 键 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `weight` | 数字或 null | 是 | 训练计划单位，和动作的 `load_type` 一致 |
| `reps` | 整数或 null | 是 | 做了几下，计时动作则是秒数 |
| `rpe` | 数字或 null | 否 | 5 到 10 |
| `done` | 布尔 | 是 | 用户打勾。只有 `done` 的组会算进进度图表 |

### 定期回顾的规则

- `reviewed_at` 只由定期回顾设置，记录页绝不设置。
- 设备同步只会合并进记录：它只填空的 `cardio` 字段，绝不取代已经存在的数值、组或任何键（`assets/garmin-sync-prompt.md`）。
- 如果 `finished_at` 有值，而 `reviewed_at` 是空的或比 `finished_at` 早，这笔记录对教练来说就是「新的」。
- 记录里可以有不在排定课程里的动作（用户可能现场换动作）。保持它的 id 不变，进度图表才能追踪。
- 如果同一个部位连续两笔记录的 `injury_check` 都是 `sore`，或任何备注提到刺痛、麻木或停止信号，定期回顾要先传消息给用户，不能默默修改训练计划。

## 3. 推算的数字（不保存）

记录页和进度页从记录算出这些数字，绝不写回去：

- **估算 1RM**（每组）：`weight * (1 + reps / 30)`（Epley 公式），用 1 到 12 下的组。当天最好的是已完成组里的最大值。
- **7 日平均体重**：最近 7 个有数值的日历日的平均。
- **每块肌肉每周的有效组数**：和验证程序的算法相同，只算已完成的组。
- **出席率**：每周有 `finished_at` 的课数，除以 `weekly_layout` 排定的课数。
- **个人记录（PR）**：新的最佳估算 1RM，或同样次数下的新最佳重量。
