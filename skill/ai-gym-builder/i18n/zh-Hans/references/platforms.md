# 平台：在每个 Claude App 里要做什么

这个技能只能在 Claude 上用，因为教练的核心是一个会存数据的实时记录页，需要 Claude 的 artifact（在 Claude Code 和 Claude Desktop 里，也可以是存在磁盘上的 HTML 文件）。最后确认：2026-12-15。方案、限制和国家清单经常变动。在承诺任何事之前，先确认用户实际有哪些选项；某个功能没有时，直接说，并改用备案。

译注：Claude 并不是在每个地区都有正式服务（例如中国大陆）。下面写的地区限制以官方说明为准；不确定时，请用户看自己 App 里实际有哪些功能。

## 第 1 步：搞清楚你在哪里运行

设置之后的一切都取决于这一步。确认你在这次对话里实际能做什么，而不是这个 AI 一般能做什么：

| 问题 | 怎么判断 | 如果不行 |
|---|---|---|
| 我能做一个会存数据的实时页面吗？ | 你有能存数据的 artifact 工具 | 在 Claude Code 或 Claude Desktop 里，把记录页存成 HTML 文件。其他情况见下面 |
| 我能运行程序吗？ | 你有程序或 shell 工具 | 跳过所有需要 `scripts/` 的步骤；仔细对照规则来验证 |
| 我能读设备数据吗？ | 你的工具里有健康链接或健身连接器 | 用 `devices.md` 里的导出、截图或手动路径 |
| 我能排定期回顾吗？ | 你有定时工具，或用户的 Claude 方案有定时任务 | 用日历提醒（免费方案） |

如果判断不出来，问用户一个简短的问题：「你是在 Claude App、Claude Desktop 还是 Claude Code 里用我？用手机还是电脑？」

如果你根本不是在 Claude 里运行，就直接说：「这个教练是为 Claude 做的，因为它会做一个实时记录页，让你在上面记录、跟教练对话。其他助手目前做不出这种页面。」然后停下来。不要改用电子表格或纯文本记录。

在这次对话里实际用过一次之前，绝不声称某个功能可以用。

## 第 2 步：选择要做什么

| Claude App | 记录页 | 设备数据 | 定期回顾（`checkins.platform`） | 主要限制 |
|---|---|---|---|---|
| Claude App（网页、桌面、手机） | 会存数据的 live artifact，所有页面 | 内置 Apple 健康（iPhone）或 Health Connect（Android）链接，只限美国和付费方案（`builtin_health`）；目录和自定义连接器（`connector`） | `claude_scheduled_task` 或 `claude_duet` | 定时任务需要付费方案。免费方案：一个自定义连接器 |
| Claude Desktop 或 Claude Code | Artifact，或存在磁盘上的 HTML 文件 | 以上全部，加上本机 MCP 服务器（Garmin 高端选项，以及把数据送给 Duet 的 Garmin 中继） | `claude_scheduled_task` | 使用电脑上文件夹的任务，只在电脑醒着时运行 |

## Claude

### 记录页
做完整的 artifact。训练计划存成一笔记录，每天的记录各自一笔，以日期为键（见 `data-model.md`）。声明 artifact 的存数据（db）功能，并设置只有拥有者能读写，这样用户分享链接给任何人，对方都看不到也改不了他的记录：`{"db": {"rules": [{"path": "plan", "read": "owner", "write": "owner"}, {"path": "logs", "read": "owner", "write": "owner"}]}}`。先发布页面，再声明。然后把训练计划存成 `plan/current` 这笔记录，因为页面自己绝不会写入初始数据。如果这次对话不能用保存空间，就改用 HTML 文件，并告诉用户他的数据存在哪里。

### 设备数据
- **Apple 健康（iPhone）和 Health Connect（Android）：** 内置在 Claude 手机 App 里。Beta 版，只限美国，Pro、Max 或 Ultra 方案。只读。存成 `data_path: "builtin_health"`，`devices` 放 `apple_watch` 或 `health_connect`（或手表品牌）。[1][2] 官方没有说明定时任务能不能用，所以在告诉用户教练会看到之前，先用一次真正的定期回顾测试。
- **目录连接器：** 在连接器目录搜索用户的设备。远程连接器在所有 Claude App 里都能用，包括手机，因为它们是从 Anthropic 那端连接的。[3]
- **自定义连接器（远程 MCP）：** 所有方案都能用，但免费账号只能有一个。[3]
- **本机 MCP 服务器**（Garmin 高端选项）只能在 Claude Desktop、Claude Code 或本机 Cowork 对话里用。网页、手机或云端对话都不行。[3]

### 定期回顾
- **Claude 定时任务（默认）。** 所有付费方案都有（Pro、Max、Ultra、Team、Enterprise）。可以在对话里或在 claude.ai/scheduled-task 创建。没有绑文件夹的任务在云端运行，电脑睡着或 App 关着也会跑。使用电脑上文件夹，或开了「Require this computer」的任务，只有在电脑醒着、Claude Desktop 开着时才会运行。[4] 教练的任务不要绑文件夹，让它在云端跑。
  - 每次运行都从头开始，所以任务提示词必须包含一切：完整使用 `assets/checkin-prompt.md`。[4]
  - 设成「Always ask」的连接器，可能让运行卡住或跳过那个工具。请用户在任务里允许记录页和设备工具。[4]
- **Claude Duet（选项）。** Anthropic 的主动式 agent。2026 年 12 月 10 日起结束研究预览、不用排候补，开放给 150 多个国家的 Pro、Max、Ultra 和 Team 方案；欧洲经济区、英国和瑞士列为下一批。它在自己的云端电脑上运行，支持 iOS、Android、Mac 和网页。[5][6] 已经在用 Duet 的用户可以选它。第一版仍以定时任务为主。Duet 在云端运行，连不到本机 MCP 服务器，所以有 Garmin 的 Duet 用户要用 Garmin 中继：Claude Desktop 运行 `assets/garmin-sync-prompt.md`，把有氧数字合并进记录页，Duet 再从那里读（见 `devices.md`）。不用公开信道，也不用架服务器。
- **免费方案：** 没有定时任务。用日历提醒。

## 免费方案：日历提醒（`calendar_reminder`）

一定可以用，也是免费方案唯一的选项，因为免费方案没有定时任务。在定期回顾的时间加一个重复的日历活动，文本是：「教练回顾：打开 Claude，粘贴记录页的拷贝摘要，请它帮你回顾。」记录页的「拷贝摘要」按钮会产生一小段文本让用户粘贴。在记录页上诚实标示：回顾是在用户粘贴时才发生，不是自动的。

## 定期回顾的诚实规则

只有在 `checkins.verified_at` 有值时，记录页才可以写「教练会在 HH:MM 看你的记录」。设置方式：

1. 在用户的平台上创建定时。
2. 立刻运行一次（多数平台有「立即运行」；没有的话，就排一个几分钟后的测试）。
3. 确认这次运行读到了记录并写下回顾（检查测试记录的 `reviewed_at`；日历提醒则确认提醒有送到，而且粘贴的摘要有被回顾）。
4. 这时才把 `verified_at` 设成那次运行的时间。

任何一步失败，就保持 `verified_at: null`，把 `platform` 设成 `calendar_reminder`，并告诉用户哪里没成功。

## 数据源

2026-12-15 确认。

1. Claude Help Center, Use Claude with iOS apps: https://support.claude.com/en/articles/11869619-use-claude-with-ios-apps
2. Claude Help Center, Use Claude with Android apps: https://support.claude.com/en/articles/11869629-use-claude-with-android-apps
3. Claude Help Center, Get started with custom connectors using remote MCP: https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
4. Claude docs, Scheduled tasks: https://claude.com/docs/cowork/scheduled-tasks
5. 9to5Mac, "Claude Duet drops waitlist, expands to more than 150 countries" (10 Dec 2026): https://9to5mac.com/2026/12/10/claude-duet-drops-waitlist-expands-to-more-than-150-countries
6. Digital Trends, "Claude Duet is out of research preview and open to anyone on a paid plan in 150 countries": https://digitaltrends.com/computing/claude-duet-is-out-of-research-preview-and-open-to-anyone-on-a-paid-plan-in-150-countries
