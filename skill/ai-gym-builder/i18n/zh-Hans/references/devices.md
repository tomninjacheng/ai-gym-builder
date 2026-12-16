# 设备：教练怎么拿到手表和戒指的数据

最后确认：2026-12-15。连接器目录、方案和国家限制经常变动。在向用户承诺任何路径之前，先确认他的 AI 今天提供什么（搜索它的连接器或应用程序目录），把这份文档当作出发的地图，不是最终答案。

## 最优先的规则

设备数据是加分项。记录页和定期回顾在完全没有设备的情况下也必须完整运作。绝不因为设备连不上而延后训练计划。

技能绝不自己做设备链接，也绝不经手设备密码。它依照下列顺序，挑用户的 AI 已经支持、最简单的路径：

1. **内置健康链接。** Claude 本身的 Apple 健康链接（iPhone 上的 Claude），或 Health Connect 链接（Android 上的 Claude）。`data_path: "builtin_health"`。
2. **现成的连接器。** AI 目录里的连接器，通常由第三方经营。`data_path: "connector"`。
3. **社群 MCP 服务器。** 高端选项，给在桌面版 AI 上的技术型用户。`data_path: "community_mcp"`。绝不当默认。
4. **导出档。** 从设备的 App 导出一次的文件，上传到对话。`data_path: "export"`。
5. **截图或拷贝粘贴。** 用户分享他在意的数字。`data_path: "screenshot"`。
6. **只用手动记录。** 记录页的输入栏。`data_path: "manual"`。

设备存在 `profile.devices`（`apple_watch`、`garmin`、`whoop`、`oura`、`fitbit`、`health_connect`、`other`），路径存在 `profile.data_path`。绝不把 token、密钥、email 或密码存进训练计划。

## 快速选择表

| 设备（`devices`） | 目前最简单的路径（`data_path`） | 高端路径（`data_path`） | 一定可行 |
|---|---|---|---|
| Garmin（`garmin`） | AI 目录里的连接器，第三方（`connector`） | Garmin 官方 Personal API 密钥搭配自己架的服务器，或非官方社群服务器，见下方警告（`community_mcp`）。Duet 用户：从 Claude Desktop 转送的 Garmin 中继 | 截图、手动 |
| Apple Watch / Apple 健康（`apple_watch`） | iPhone 上 Claude 内置的 Apple 健康链接，有国家和方案限制（`builtin_health`） | 导出档（`export`），或会推送数据的付费 iPhone App（`connector`） | 截图、手动 |
| Android 手机或手表（`health_connect`） | Claude 内置的 Health Connect 链接，限美国和付费方案（`builtin_health`） | 读取 Health Connect 的连接器（`connector`） | 截图、手动 |
| Whoop（`whoop`） | AI 目录里的连接器，第三方（`connector`） | Whoop 官方 API 搭配自己架的服务器（`community_mcp`） | 截图、手动 |
| Oura（`oura`） | AI 目录里的连接器，第三方（`connector`） | Oura 官方 API 搭配自己架的服务器（`community_mcp`） | 截图、手动 |
| Fitbit / Pixel Watch（`fitbit`） | 在 Android 上同步到 Health Connect，再用内置链接（`builtin_health`），或支持 Google Health 的连接器（`connector`） | Google Health API，需要开发者审查（`community_mcp`） | 截图、手动 |
| 没有（空清单） | 手动记录（`manual`） | 无 | 手动 |

每一列的「截图」都是 `data_path: "screenshot"`，「手动」都是 `data_path: "manual"`。

## 教练实际会用到什么

设备的部分要保持精简。教练是力量教练，只需要几个数字：

| 数字 | 放在记录的哪里 | 教练怎么用 |
|---|---|---|
| 有氧：类型、分钟数、距离、平均和最大心率 | 记录的 `cardio`，`source: "device"` | 每周有氧分钟数，以及发现腿日前一天的高强度跑步 |
| 睡眠时数 | `sleep_hours` | 解释某次练得不好的背景。本身绝不是修改训练计划的理由 |
| 静止心率或 HRV 趋势 | 不保存。只在定期回顾时读取 | 只当背景。一天的下降没有意义；持续一周以上的趋势最多提一次 |
| 智能体重计的体重 | `bodyweight` | 和手动输入的体重一样算 7 日平均 |

用户说的优先于设备说的。如果手表显示「恢复不足」，但用户记录精神 4 分（满分 5）而且次数都做到了，就照用户的。绝不用设备数字诊断任何事。

设置时读一次最近 2 到 4 周当作基准，之后每次定期回顾只读新的日子。

## 技能一定要告诉用户的事

在任何连接之前，用白话说明：

- 你选了哪条路径、为什么，
- 教练会看到什么（例如：「训练记录、训练中的心率和睡眠时数」），
- 连接器或社群服务器是第三方经营的，不是我们，用户登录前要确定自己信任它，
- 怎么中断连接（下方依设备列出），
- 你绝不会问他的设备密码，他也绝不应该把密码贴进对话。

如果用户还是贴了密码，告诉他不要分享，不要重复它、不要存它，并建议他去改密码。

**译注：华语地区用户。**

- 下面多数内置健康链接限美国使用。台湾、香港和中国大陆的用户，多半要用连接器、截图或手动记录。设置时先确认，不要先承诺。
- 中国大陆的 Garmin 账号（Garmin Connect 中国区）和国际区是分开的。下面的连接器、Personal API 和社群服务器是否支持中国区账号，使用前要先确认。
- 华为、小米、OPPO 等其他品牌记成 `devices: ["other"]`，通常用截图或手动记录。

---

## Garmin

### 最简单：AI 目录里的连接器

有几个第三方服务能通过一次登录，把 Garmin（和其他品牌）接到 Claude。它们用的是 Garmin 官方的合作伙伴访问权限，不是用户的密码。大多是付费订阅，而且这些公司不是 Garmin。不要写死某一家厂商：在用户的连接器目录搜索「Garmin」，把找到的列出来，列表上有价格就一起给。

要告诉用户的限制：
- 这是第三方。用户在厂商的页面登录，不是在对话里。
- Garmin 官方的合作伙伴访问，在用户第一次连接时可能只会送大约最近一个月的历史数据。更早的数据要用导出档。[3]
- 中断连接：在 AI 的设置里移除连接器，并在 Garmin Connect 的「已链接的应用程序」里移除该厂商。

### 高端 A（官方、不用密码）：Garmin Personal API 密钥

2026 年 10 月，Garmin 在 Connect 开发者计划里开放了个人（Personal）等级。任何 Garmin 用户都可以在网页版 Garmin Connect 自己创建 API 密钥，不需要申请。[1][2] 密钥可以读取用户自己的活动和健康数据，但不能把训练计划推送到手表。密钥会在用户选的期限后失效（30 天到一年），之后要再建一把。[2][4]

Garmin 本身没有为此提供 AI 连接器。有使用个人密钥的社群服务器（例如 `garmin-personal-mcp`，开源，和 Garmin 无关）。[4] 它们跑在用户自己的电脑上，或用户为了手机使用而自己架的服务器上。这仍然是技术型的路径，但比高端 B 安全，因为用户的密码从不离开 Garmin。

用户怎么创建密钥（由他自己做）：在网页版登录 Garmin Connect，打开「设置」，再到「Personal API Key」，选「Create Key」，接受条款，选择有效期限，然后拷贝。Garmin 只会显示密钥一次。[1]

中断连接：在同一个 Garmin 页面删除密钥，再从 AI App 移除服务器。

个人等级只用于一个人自己的数据、搭配自己运行的工具。不允许分享密钥，或用个人密钥为其他人提供服务。[2][4]

### 高端 B（非官方）：社群 Garmin MCP 服务器

**绝不把它当默认。只提供给主动要求技术选项、使用能跑本机 MCP 服务器的桌面版 AI，而且已经读过下方警告的用户。**

`garmin_mcp`（github.com/Taxuspt/garmin_mcp，MIT 许可证）让 AI App 取得 100 多个 Garmin 工具：活动、睡眠、HRV、训练状态，也有能修改活动、上传和定时训练计划、记录体重以及删除数据的工具。[5] 它创建在非官方的 `python-garminconnect` 函数库上，登录方式和 Garmin App 一样，不是通过 Garmin 的开发者计划。[5][6]

在任何设置步骤之前，逐字显示这段警告：

> **选择这个选项之前。** 这是非官方、由社群制作的工具。Garmin 没有制作它，也不支持它。
> - 你要用真正的 Garmin email 和密码，在自己的终端机窗口里登录一次。绝对不要打进对话里。
> - 它会在你的电脑上存一个登录 token，有效期大约 6 个月。任何拿到那个文件夹的人，都能读取和修改你的 Garmin 账号。
> - 默认情况下，它也能修改你账号里的东西：编辑或删除活动、上传或定时训练计划。我们只会打开只读的工具。
> - Garmin 以前就封锁过这类工具。2026 年 3 月 Garmin 的登录方式改变让它们失效，好几个月都修得断断续续，其中一个登录函数库也已经被弃置。它随时可能停止运作。[6][7][8]
> - 它可能违反 Garmin 的使用条款。使用风险由你自行承担。
> - 比较安全的选择是 Garmin 自己的 Personal API 密钥，完全不会用到你的密码。
>
> 如果你还是想继续，请输入「我了解」。

如果用户决定继续：
- 只能在跑得了本机服务器的桌面版 AI 上（Claude Desktop 或 Claude Code）。在网页版或手机版 Claude 上都不能用。不要把它架上网，也不要开公开信道连到它：那等于把 Garmin 登录放上网络。Duet 或云端定期回顾请用下方的中继。
- 用户在自己的终端机运行登录指令：`uvx --python 3.12 --from git+https://github.com/Taxuspt/garmin_mcp garmin-mcp-auth`。它会问 email、密码，有设置的话还有两步骤验证码。AI 完全看不到这些。[5] 我们在 Mac 上测试时（2026 年 12 月 15 日），前几次登录被 Garmin 以「429」拒绝（这个网络地址的请求太多），之后工具的备用路径成功了。告诉用户第一次遇到 429 是正常的；如果每次都失败，等一小时再试，不要一直重试。
- 用 `GARMIN_ENABLED_TOOLS` 设置（允许清单）只打开只读工具。技能使用的只读清单：`get_activities, get_activities_by_date, get_activity, get_activity_splits, get_body_battery, get_daily_steps, get_heart_rates_summary, get_hrv_data, get_sleep_data, get_sleep_summary, get_stats, get_stress_summary, get_training_readiness, get_training_status, get_user_summary, get_unit_system, get_heart_rate_zones`。这是服务器的 `minimal` 设置档，拿掉了个人文件和姓名的工具，所以教练永远读不到用户的名字。[5]
- 用 `scripts/add_mcp_server.py` 把服务器加进 Claude Desktop，不要手动改。Claude Desktop 的设置档也存着 App 自己的设置，而且我们测试时「Edit Config」菜单根本没出现。请用户先结束 Claude Desktop，再在终端机运行 `python3 scripts/add_mcp_server.py --preset garmin-readonly`（可以先加 `--dry-run` 看会改什么）。它会创建有时间戳记的备份，只加入只读的 `garmin` 项目，不会覆盖已经存在的项目，macOS 和 Windows 都能用。然后重新打开 Claude Desktop，确认工具菜单里有 `garmin`，共 17 个工具，全部以 `get_` 开头。
- 中断连接：从 AI App 的 MCP 设置移除 `garmin` 项目，再删掉存下来的登录档：`rm -rf ~/.garminconnect ~/.garminconnect_base64`。[5]
- 依活动的 `type` 字段对应，不要看名称（名称是自由文本，常常是用户的语言）。距离的单位是公尺、时间是秒；换算成用户的单位。睡眠或每日工具回传空的 `{}`，代表没有记录或没有同步，绝不是 0 小时。
- 坏掉的时候，不要陪用户调试 Garmin 的登录。改用截图或手动记录，并直接说明。

### Duet 用的 Garmin 中继（建议有 Garmin 的 Duet 用户使用）

Duet 和云端定时任务跑在 Anthropic 的电脑上，所以连不到用户电脑上的 Garmin 服务器。中继可以补上这个缺口，而且不会把任何东西暴露在网络上：

1. **Claude Desktop 读 Garmin、写入记录页。** 练完之后，用户在 Claude Desktop 运行 `assets/garmin-sync-prompt.md`（说「把我的 Garmin 同步到健身记录页」，或设成每天晚上的 Desktop 定时任务）。它通过本机只读的 `garmin` 服务器读取最新的活动，把 `type`、`minutes`、`distance`、`avg_hr` 和 `max_hr` 合并进记录页保存数据里的 `logs/<date>.cardio`，并标上 `source: "device"`。
2. **Duet 读记录页。** 定期回顾（`assets/checkin-prompt.md`，`checkins.platform: "claude_duet"`）照常读取记录，就会看到有氧数字。Duet 完全不需要 Garmin 的访问权限。

同步提示词强制运行的规则，填写时不能放宽：

- **只合并，绝不覆盖。** 它只补上缺少的有氧字段，绝不取代任何数值，也不碰组数、备注或回顾字段，所以用户记完力量训练后再同步，也不会把记录洗掉。
- 只处理有氧。力量训练活动会跳过，因为用户在记录页记录那些组。
- 不存名称、地点或 GPS：只有活动类型和数字。

要告诉用户的事：

- 需要他的电脑和 Claude Desktop，并打开 Garmin 服务器和 Claude artifacts 连接器。使用本机服务器的 Desktop 定时任务，只有在电脑醒着、App 开着时才会运行，所以同步会往回看 3 天补齐。
- 错过一次同步，定期回顾照样会跑，只是那天没有有氧数字。
- 先设置好 Garmin 服务器（上方的高端 B 只读默认，或给高端 A Personal API 密钥用的本机服务器）。

存成 `devices: ["garmin"]`、`data_path: "community_mcp"`。2026 年 12 月 15 日用只读的 `garmin_mcp` 默认和一个虚构的测试记录页完整测试过。

### 一定可行

- **截图：** 用户分享 Garmin Connect 的活动或睡眠页面。读出数字，保存前先跟他确认一次。
- **导出档：** Garmin 让用户在网页版 Garmin Connect 下载单一活动档，或申请导出整个账号的数据。只用来创建一次性的基准。

---

## Apple Watch 和 Apple 健康

Apple 健康的数据存在 iPhone 上。Apple 没有云端 API，所以任何实时链接都必须来自手机上的 App。

### 最简单：Claude 本身的 Apple 健康链接（只限 iPhone）

- **Claude：** Claude iPhone App 可以在对话中读取 Apple 健康。Beta 版，只限美国，Pro、Max 或 Ultra 方案。用户在 App 里问健身问题时，iOS 会显示标准的权限页面，让他选要分享哪些数据（活动、体能训练、心率和 HRV、身体测量、睡眠等）。关闭方式：iPhone「设置」→「健康」→「数据取用权限与设备」→ Claude。[9][10] 官方没有说明定时的定期回顾能不能读 Apple 健康，依赖它之前先测试。

告诉用户：AI 只有在他使用 App 或定期回顾运行时才会读数据，而且他随时可以在 iPhone 设置里移除权限。

### 中间路径：会推送数据的付费 iPhone App

Health Auto Export 这类 App 可以定时把 Apple 健康的数据送到 AI 读得到的文件或服务器。要付费也要设置。只有在用户要求自动同步、而他所在的国家又不能用内置链接时才提。[3]

### 导出档

在 iPhone 上：打开「健康」App，点大头贴，再点「输出所有健康数据」。它会产生一个很大的 XML 档。[11] 这是一次性的副本，长期用户的文件常常非常大，所以只用来创建基准，而且只在能用程序读大文件的 AI 上用（例如有程序运行功能的 Claude）。之后请用户把文件删掉。

### 一定可行

「健身」或「健康」App 摘要的截图，或手动记录。

---

## Android 手机（Health Connect）

很多 Android 手表和 App 会同步到 Health Connect，也就是 Google 存在手机上的健康数据库。

- **Claude：** Claude Android App 可以在对话中读取 Health Connect。Beta 版，只限美国，Pro、Max 或 Ultra 方案，Android 14 以上，工作文件夹不能用。它只读，绝不写入。关闭方式：设置 → 应用程序 → Health Connect → 应用程序权限 → Claude。[12]
- 这类用户存成 `devices: ["health_connect"]`，除非他的手表是列出的品牌（Pixel Watch 是 `fitbit`，Garmin 是 `garmin`）。Claude 链接用 `data_path: "builtin_health"`，读取 Health Connect 的目录连接器用 `"connector"`。

---

## Whoop

### 最简单：AI 目录里的连接器

Claude 目录里的第三方连接器通过 Whoop 官方登录支持 Whoop。搜索「Whoop」，把找到的列出来。第三方规则同上。

### 高端：Whoop 官方 API

Whoop 有公开的开发者平台。任何有 Whoop 账号的人都可以登录开发者后台创建 App。[13] 访问用标准登录流程（OAuth），数据只读：恢复（包括 HRV 和静止心率）、睡眠、每日负荷、训练和身体测量。[14] 有以它为基础的社群 MCP 服务器，但需要用户自己创建开发者 App，所以只适合技术型用户。

中断连接：移除连接器或服务器，并在 Whoop 账号撤销该 App。

### 一定可行

Whoop 恢复和负荷页面的截图，或手动记录。

---

## Oura

### 最简单：AI 目录里的连接器

第三方连接器通过 Oura 官方登录支持 Oura。搜索「Oura」，把找到的列出来。

### 高端：Oura 官方 API

Oura 的 API（第 2 版）现在使用标准登录流程（OAuth）。它的文档把旧的个人访问 token 标为已淘汰，所以要求个人 token 的社群服务器可能会失效。[15] 优先用连接器。

中断连接：移除连接器，并在 Oura 账号设置里撤销访问。

### 一定可行

Oura 睡眠和准备度页面的截图，或手动记录。

---

## Fitbit 和 Pixel Watch

2026 年的大改变：旧的 Fitbit Web API 在 2026 年 11 月 2 日关闭。取代它的是 Google Health API，而它所有的数据范围都需要 Google 的隐私与安全审查，所以自架的小服务器不切实际。[16] Fitbit App 本身也在 2026 年 5 月改名为 Google Health App，用户必须用 Google 账号。[17][18]

要告诉用户的事：
- **任何使用旧 Fitbit API 的工具或 MCP 服务器都已经不能用了。** 不要推荐。
- **Android：** 在 Google Health App 打开同步到 Health Connect，有的话再用 AI 的 Health Connect 链接（Claude，美国）。保留 `devices: ["fitbit"]`，设 `data_path: "builtin_health"`。
- **iPhone：** 如果 Google Health App 会同步到他手机上的 Apple 健康，就适用上面的 Apple 健康路径。
- **连接器：** 有些第三方连接器把「Google Health」列为数据源。搜索目录。
- 其他情况用截图或手动记录。

Google 自己的 Health Coach（在 Google Health App 里，付费 Premium）是另一个产品，不会接进这个技能。

---

## 手动记录（没有设备）

这是完整的选项，不是备案。记录页可以记录组数、次数、RPE、体重、有氧分钟数、精神、睡眠时数和备注。直接告诉用户：「不需要手表。如果之后想在回顾里看到心率或睡眠，打在备注里或传截图就可以。」

---

## 数据源

2026-12-15 确认。厂商指南有特别标示，因为它们在卖竞争产品。

1. Garmin, Personal API key: https://developer.garmin.com/gc-developer-program/personal/personal-api/
2. Garmin Rumors, "Garmin Revamps Its Connect Developer API With Personal, Starter, and Enterprise Access" (21 Oct 2026): https://garminrumors.com/garmin-connect-developer-program-personal-starter-enterprise/
3. athletedata, "Best Fitness MCP Servers (2026)"（厂商指南）: https://www.athletedata.health/guides/best-fitness-mcp-servers
4. Shape, "How to Use the Garmin Personal API with Claude and ChatGPT"（厂商指南）: https://shapecalendar.com/guides/garmin-personal-api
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
