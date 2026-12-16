# Platforms: what to build in each Claude app

This skill runs on Claude only, because the coach is built around a live tracker page with saved data, which needs Claude's artifacts (or, in Claude Code and Claude Desktop, an HTML file on disk). Last checked: 2026-12-15. Plans, limits and country lists change often. Check the user's real options before you promise anything, and when a feature is missing, say so and use the fallback.

## Step 1: find out where you are running

Everything after setup depends on this. Check what you can actually do in this session, not what the AI can do in general:

| Question | How to tell | If no |
|---|---|---|
| Can I make a live page with saved data? | You have an artifact tool that can store data | In Claude Code or Claude Desktop, save the tracker as an HTML file. Anywhere else, see below |
| Can I run code? | You have a code or shell tool | Skip anything that needs `scripts/`; validate by reading the rules carefully |
| Can I read device data? | A health link or fitness connector is listed in your tools | Use the export, screenshot or manual paths in `devices.md` |
| Can I schedule a check-in? | You have a scheduling tool, or the user's Claude plan shows scheduled tasks | Use a calendar reminder (Free plan) |

If you cannot tell, ask the user one short question: "Are you using me in the Claude app, Claude Desktop or Claude Code? On phone or computer?"

If you are not running in Claude at all, say so plainly: "This coach is built for Claude, because it makes a live tracker page you log on and talk to your coach through. Other assistants cannot build that page yet." Then stop. Do not fall back to a spreadsheet or a text log.

Never claim a feature works until you have used it once in this session.

## Step 2: pick the build

| Claude app | Tracker | Device data | Check-in (`checkins.platform`) | Main limits |
|---|---|---|---|---|
| Claude app (web, desktop, mobile) | Live artifact with saved data, all screens | Built-in Apple Health (iPhone) or Health Connect (Android) link, US and paid plans only (`builtin_health`); directory and custom connectors (`connector`) | `claude_scheduled_task`, or `claude_duet` | Scheduled tasks need a paid plan. Free plan: one custom connector |
| Claude Desktop or Claude Code | Artifact, or HTML file on disk | All of the above, plus local MCP servers (the advanced Garmin options, and the Garmin relay that feeds Duet) | `claude_scheduled_task` | Tasks that use a folder on the computer run only while it is awake |

## Claude

### Tracker
Build the full artifact. Store the plan as one record and each day's log as its own record keyed by date (see `data-model.md`). Declare the artifact's saved-data (db) capability with owner-only rules, so nobody the user shares the link with can read or change their logs: `{"db": {"rules": [{"path": "plan", "read": "owner", "write": "owner"}, {"path": "logs", "read": "owner", "write": "owner"}]}}`. Publish the page first, then declare. Then save the plan as the `plan/current` record, since the page never writes starter data itself. If saved storage is not available in this session, fall back to the HTML file and tell the user where their data lives.

### Device data
- **Apple Health (iPhone) and Health Connect (Android):** built into the Claude mobile apps. Beta, US only, Pro, Max or Ultra plans. Read-only. Save as `data_path: "builtin_health"`, with `devices` holding `apple_watch` or `health_connect` (or the watch brand). [1][2] Not documented for scheduled tasks, so test it in a real check-in run before you tell the user the coach will see it.
- **Directory connectors:** search the connectors directory for the user's device. Remote connectors work in every Claude app, including mobile, because they connect from Anthropic's side. [3]
- **Custom connectors (remote MCP):** available on all plans, but Free accounts get only one. [3]
- **Local MCP servers** (the Garmin advanced options) work only in Claude Desktop, Claude Code, or a local Cowork session. Not on the web, mobile, or in cloud sessions. [3]

### Check-ins
- **Claude scheduled tasks (default).** Available on all paid plans (Pro, Max, Ultra, Team, Enterprise). Create one from the conversation or at claude.ai/scheduled-task. A task with no folder runs in the cloud, even when the computer is asleep or the app is closed. A task that uses a folder on the computer, or has "Require this computer" on, runs only while the computer is awake and Claude Desktop is open. [4] For the coach, set it up without a folder so it runs in the cloud.
  - Each run starts fresh, so the task prompt must contain everything: use `assets/checkin-prompt.md` in full. [4]
  - A connector set to "Always ask" can make the run wait or skip that tool. Ask the user to allow the tracker and device tools for the task. [4]
- **Claude Duet (option).** Anthropic's proactive agent. Since 10 December 2026 it is out of research preview with no waitlist, for Pro, Max, Ultra and Team plans in more than 150 countries; the EEA, UK and Switzerland are listed as coming next. It runs on its own cloud computer, on iOS, Android, Mac and the web. [5][6] Offer it as an option for users who already use Duet. Version 1 still leads with scheduled tasks. Duet runs in the cloud and cannot reach local MCP servers, so a Duet user with a Garmin uses the Garmin relay: Claude Desktop runs `assets/garmin-sync-prompt.md` and merges the cardio numbers into the tracker, and Duet reads them from there (see `devices.md`). No public tunnel or hosted server.
- **Free plan:** no scheduled tasks. Use a calendar reminder.

## Free plan: calendar reminder (`calendar_reminder`)

Always available, and the only option on the Free plan, which has no scheduled tasks. Add a repeating calendar event at the check-in time with the text: "Coach check-in: open Claude, paste your copy-summary from the tracker, and ask for your review." The tracker's copy-summary button gives a short text block the user pastes. Mark this honestly in the tracker: the review happens when the user pastes, not automatically.

## The honesty rule for check-ins

The tracker may say "your coach reviews this at HH:MM" only when `checkins.verified_at` is set. To set it:

1. Create the schedule on the user's platform.
2. Run it once right away (most platforms have a "run now" option; if not, schedule a test a few minutes ahead).
3. Confirm the run read the logs and wrote a review (check `reviewed_at` on a test log; for a calendar reminder, check the reminder arrived and the pasted summary was reviewed).
4. Only then set `verified_at` to the time of that run.

If any step fails, keep `verified_at: null`, set `platform` to `calendar_reminder`, and tell the user what did not work.

## Sources

Checked on 2026-12-15.

1. Claude Help Center, Use Claude with iOS apps: https://support.claude.com/en/articles/11869619-use-claude-with-ios-apps
2. Claude Help Center, Use Claude with Android apps: https://support.claude.com/en/articles/11869629-use-claude-with-android-apps
3. Claude Help Center, Get started with custom connectors using remote MCP: https://support.claude.com/en/articles/11175166-get-started-with-custom-connectors-using-remote-mcp
4. Claude docs, Scheduled tasks: https://claude.com/docs/cowork/scheduled-tasks
5. 9to5Mac, "Claude Duet drops waitlist, expands to more than 150 countries" (10 Dec 2026): https://9to5mac.com/2026/12/10/claude-duet-drops-waitlist-expands-to-more-than-150-countries
6. Digital Trends, "Claude Duet is out of research preview and open to anyone on a paid plan in 150 countries": https://digitaltrends.com/computing/claude-duet-is-out-of-research-preview-and-open-to-anyone-on-a-paid-plan-in-150-countries
