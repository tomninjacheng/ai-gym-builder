# Devices: how the coach gets watch and ring data

Last checked: 2026-12-15. Connector directories, plans and country limits change often. Before you promise a path to the user, check what their AI offers today (search its connector or app directory) and treat this file as a starting map, not the final word.

## The rule that comes first

Device data is a bonus. The tracker and the check-in must work fully with no device at all. Never delay a plan because a device link is not working.

The skill never builds its own device link and never handles a device password. It picks the easiest path the user's AI already supports, in this order:

1. **Built-in health link.** Claude's own Apple Health link (Claude on iPhone) or Health Connect link (Claude on Android). `data_path: "builtin_health"`.
2. **Ready-made connector.** A connector from the AI's directory, usually run by a third party. `data_path: "connector"`.
3. **Community MCP server.** Advanced, for technical users on a desktop AI. `data_path: "community_mcp"`. Never the default.
4. **Export file.** A one-off file from the device's app, uploaded to the chat. `data_path: "export"`.
5. **Screenshot or copy-paste.** The user shares the numbers they care about. `data_path: "screenshot"`.
6. **Manual log only.** The tracker inputs. `data_path: "manual"`.

Save the device in `profile.devices` (`apple_watch`, `garmin`, `whoop`, `oura`, `fitbit`, `health_connect`, `other`) and the path in `profile.data_path`. Never save tokens, keys, emails or passwords in the plan.

## Quick pick table

| Device (`devices`) | Easiest path today (`data_path`) | Advanced path (`data_path`) | Always works |
|---|---|---|---|
| Garmin (`garmin`) | Connector from the AI's directory, third party (`connector`) | Official Garmin Personal API key with a self-run server, or the unofficial community server, see the warning below (`community_mcp`). Duet users: the Garmin relay from Claude Desktop | Screenshot, manual |
| Apple Watch / Apple Health (`apple_watch`) | Claude's built-in Apple Health link on iPhone, country and plan limits (`builtin_health`) | Export file (`export`), or a paid iPhone app that pushes data (`connector`) | Screenshot, manual |
| Android phone or watch (`health_connect`) | Claude built-in Health Connect link, US and paid plans (`builtin_health`) | Connector that reads Health Connect (`connector`) | Screenshot, manual |
| Whoop (`whoop`) | Connector from the AI's directory, third party (`connector`) | Official Whoop API with a self-run server (`community_mcp`) | Screenshot, manual |
| Oura (`oura`) | Connector from the AI's directory, third party (`connector`) | Official Oura API with a self-run server (`community_mcp`) | Screenshot, manual |
| Fitbit / Pixel Watch (`fitbit`) | Sync to Health Connect on Android, then the built-in link (`builtin_health`), or a connector that supports Google Health (`connector`) | Google Health API, developer review needed (`community_mcp`) | Screenshot, manual |
| None (empty list) | Manual log (`manual`) | None | Manual |

"Screenshot" is `data_path: "screenshot"` and "manual" is `data_path: "manual"` in every row.

## What the coach actually uses

Keep the device part small. The coach is a strength coach, so it needs only a few numbers:

| Number | Where it goes in the logs | How the coach uses it |
|---|---|---|
| Cardio sessions: type, minutes, distance, average and max heart rate | `cardio` on the log entry, `source: "device"` | Weekly cardio minutes, and spotting hard runs before leg day |
| Sleep hours | `sleep_hours` | Context for a bad session. Never a reason by itself to change the plan |
| Resting heart rate or HRV trend | Not stored. Read at check-in time only | Context only. A one-day dip means nothing; mention a trend over a week or more at most once |
| Bodyweight from a smart scale | `bodyweight` | Same 7-day average as typed weights |

What the user says beats what the device says. If the watch shows a "low recovery" score but the user logged energy 4 out of 5 and hit their reps, follow the user. Never use device numbers to diagnose anything.

Read the last 2 to 4 weeks once as a baseline during setup, then only new days at each check-in.

## What the skill tells every user

Before any connection, say in plain words:

- which path you picked and why,
- what the coach will see (for example: "workouts, heart rate during workouts, and sleep hours"),
- that a connector or community server is run by a third party, not by us, and the user should trust it before signing in,
- how to disconnect (listed per device below),
- that you will never ask for their device password, and they should never paste it into the chat.

If the user pastes a password anyway, tell them not to share it, do not repeat it, do not save it, and suggest they change it.

---

## Garmin

### Easiest: a connector from the AI's directory

Several third-party services connect Garmin (plus other brands) to Claude through one sign-in. They use Garmin's official partner access, not the user's password. Most are paid subscriptions, and the companies are not Garmin. Do not hard-code one vendor: search the user's connector directory for "Garmin" and show what is there, with the price if the listing shows it.

Limits to tell the user:
- It is a third party. The user signs in on the vendor's page, not in the chat.
- Garmin's official partner access may only send about the last month of history when a user first connects. Older history needs an export file. [3]
- To disconnect: remove the connector in the AI's settings, and remove the vendor under Garmin Connect's connected apps.

### Advanced A (official, no password): Garmin Personal API key

In October 2026 Garmin opened a Personal tier of its Connect Developer Program. Any Garmin user can create their own API key in Garmin Connect on the web, with no application. [1][2] The key gives read access to the user's own activity and health data. It cannot push workouts to the watch. Keys expire after a period the user picks (30 days up to one year), so they must make a new one later. [2][4]

Garmin itself does not offer an AI connector for this. Community servers that use the personal key exist (for example `garmin-personal-mcp`, open source, not affiliated with Garmin). [4] They run on the user's own computer, or on a server the user hosts for phone use. This is still a technical path, but it is safer than Advanced B because the user's password never leaves Garmin.

How the user makes a key (they do it themselves): sign in to Garmin Connect on the web, open Settings, then Personal API Key, choose Create Key, accept the terms, pick how long it lasts, and copy it. Garmin shows the key only once. [1]

To disconnect: delete the key on the same Garmin page, then remove the server from the AI app.

The personal tier is for one person's own data, with tools they run themselves. Sharing a key or running a service for other people on personal keys is not allowed. [2][4]

### Advanced B (unofficial): community Garmin MCP server

**Never offer this as the default. Offer it only to a user who asks for a technical option, uses a desktop AI that can run local MCP servers, and has read the warning below.**

`garmin_mcp` (github.com/Taxuspt/garmin_mcp, MIT licence) gives an AI app over 100 Garmin tools: activities, sleep, HRV, training status, and also tools that edit activities, upload and schedule workouts, log weigh-ins, and delete things. [5] It is built on the unofficial `python-garminconnect` library, which signs in the same way the Garmin app does, not through Garmin's developer program. [5][6]

Show this warning, word for word, before any setup step:

> **Before you choose this option.** This is an unofficial, community-made tool. Garmin did not make it and does not support it.
> - You sign in with your real Garmin email and password, once, in your own Terminal window. Never type them into the chat.
> - It saves a login token on your computer that lasts about 6 months. Anyone who gets that folder can read and change your Garmin account.
> - By default it can also change things in your account: edit or delete activities, and upload or schedule workouts. We will turn on read-only tools only.
> - Garmin has blocked tools like this before. In March 2026 a Garmin sign-in change broke them, fixes were patchy for months, and one of the login libraries they used was abandoned. It may stop working at any time. [6][7][8]
> - It may go against Garmin's terms of use. Use it at your own risk.
> - A safer choice is Garmin's own Personal API key, which never uses your password.
>
> Type "I understand" if you still want to go ahead.

If the user goes ahead:
- Only on a desktop AI that runs local servers (Claude Desktop or Claude Code). It does not work in Claude on the web or mobile. Do not host it online or open a public tunnel to it: that would put a Garmin login on the internet. For Duet or a cloud check-in, use the relay below.
- The user runs the sign-in command themselves in their own Terminal: `uvx --python 3.12 --from git+https://github.com/Taxuspt/garmin_mcp garmin-mcp-auth`. It asks for email, password and, if set, the two-step code. The AI never sees these. [5] In our test on a Mac (15 Dec 2026) the first sign-in attempts were refused by Garmin with "429" (too many requests from this internet address), then the tool's fallback route worked. Tell the user a 429 is normal on the first try; if every attempt fails, wait an hour before trying again rather than retrying in a loop.
- Turn on read-only tools only, with the `GARMIN_ENABLED_TOOLS` setting (an allowlist). The read-only list the skill uses: `get_activities, get_activities_by_date, get_activity, get_activity_splits, get_body_battery, get_daily_steps, get_heart_rates_summary, get_hrv_data, get_sleep_data, get_sleep_summary, get_stats, get_stress_summary, get_training_readiness, get_training_status, get_user_summary, get_unit_system, get_heart_rate_zones`. This is the server's `minimal` profile without the profile and name tools, so the coach never reads the user's name. [5]
- Add the server to Claude Desktop with `scripts/add_mcp_server.py`, not by hand. The Claude Desktop config file also holds the app's own settings, and in our test the "Edit Config" menu was not even visible. Ask the user to quit Claude Desktop, then run `python3 scripts/add_mcp_server.py --preset garmin-readonly` in Terminal (add `--dry-run` first to show the change). It makes a timestamped backup, adds only the read-only `garmin` entry, refuses to overwrite an existing one, and works on macOS and Windows. Then reopen Claude Desktop and check the tools menu shows `garmin` with 17 tools, all starting with `get_`.
- To disconnect: remove the `garmin` entry from the AI app's MCP settings, then delete the saved login files: `rm -rf ~/.garminconnect ~/.garminconnect_base64`. [5]
- Map activities by their `type` field, not their name (names are free text, often in the user's language). Distances come in metres and durations in seconds; convert to the user's units. An empty `{}` from a sleep or daily tool means no data was recorded or synced, never 0 hours.
- When it breaks, do not debug Garmin's login with the user. Fall back to screenshots or manual logging and say so.

### Garmin relay for Duet (recommended for Duet users with a Garmin)

Duet and cloud scheduled tasks run on Anthropic's computers, so they cannot reach a Garmin server on the user's computer. The relay closes that gap without exposing anything to the internet:

1. **Claude Desktop reads Garmin and writes the tracker.** After a workout, the user runs `assets/garmin-sync-prompt.md` in Claude Desktop (by asking "Sync my Garmin to my gym tracker", or as a Desktop scheduled task each evening). It reads the latest activities through the local read-only `garmin` server and merges `type`, `minutes`, `distance`, `avg_hr` and `max_hr` into `logs/<date>.cardio` in the tracker's saved data, with `source: "device"`.
2. **Duet reads the tracker.** The check-in (`assets/checkin-prompt.md`, `checkins.platform: "claude_duet"`) reads the logs as usual and sees the cardio numbers. Duet never needs Garmin access.

Rules the sync prompt enforces, and that you must not loosen when filling it in:

- **Merge, never overwrite.** It adds only missing cardio fields. It never replaces a value or touches sets, notes or review fields, so a sync after the user has logged their lifts cannot wipe them.
- Cardio only. Strength activities are skipped, since the user logs those sets in the tracker.
- No names, places or GPS: only the activity type key and the numbers.

What to tell the user:

- It needs their computer and Claude Desktop, with the Garmin server and the Claude artifacts connector turned on. A Desktop scheduled task that uses the local server only runs while the computer is awake and the app is open, so the sync looks back 3 days to catch up.
- If a sync is missed, the check-in still runs; it just has no cardio numbers for that day.
- Set up the Garmin server first (Advanced B above, read-only preset, or a local server for the Personal API key from Advanced A).

Save as `devices: ["garmin"]`, `data_path: "community_mcp"`. Tested end to end on 15 Dec 2026 with the read-only `garmin_mcp` preset and a fictional test tracker.

### Always works

- **Screenshot:** the user shares the Garmin Connect activity or sleep screen. Read the numbers and confirm them back before saving.
- **Export file:** Garmin lets users download an activity file from Garmin Connect on the web, or request a full data export of their account. Use these only for a one-off baseline.

---

## Apple Watch and Apple Health

Apple Health keeps data on the iPhone. There is no Apple cloud API, so any live link has to come from an app on the phone.

### Easiest: Claude's own Apple Health link (iPhone only)

- **Claude:** the Claude iPhone app can read Apple Health in chat. Beta, US only, Pro, Max or Ultra plans. The user asks a fitness question in the app, and iOS shows its standard permission screen where they pick which data types to share (activity, workouts, heart rate and HRV, body measurements, sleep, and more). To turn it off: iPhone Settings, then Health, then Data Access and Devices, then Claude. [9][10] It is not documented whether a scheduled check-in can read Apple Health, so test it before relying on it.

Tell the user that the AI reads the data only when they use the app or a check-in runs, and that they can remove access in iPhone Settings at any time.

### Middle path: paid iPhone apps that push data

Apps like Health Auto Export can send Apple Health data on a schedule to a file or server that an AI can read. They cost money and need setup. Mention them only if the user asks for automatic sync and the built-in link is not available in their country. [3]

### Export file

On the iPhone: open the Health app, tap the profile picture, then "Export all health data". It makes a large file in XML format. [11] It is a one-off copy, often very large for long-time users, so use it only for a baseline, and only on an AI that can read big files with code (Claude with code execution, for example). Ask the user to delete the file after.

### Always works

Screenshot of the Fitness or Health app summary, or manual logging.

---

## Android phones (Health Connect)

Many Android watches and apps sync into Health Connect, Google's on-phone health store.

- **Claude:** the Claude Android app can read Health Connect in chat. Beta, US only, Pro, Max or Ultra plans, Android 14 or later, not in work profiles. It reads only, it never writes. To turn it off: Settings, Apps, Health Connect, App permissions, Claude. [12]
- Store these users as `devices: ["health_connect"]` unless their watch is one of the listed brands (a Pixel Watch is `fitbit`, a Garmin is `garmin`). Use `data_path: "builtin_health"` for the Claude link, or `"connector"` for a directory connector that reads Health Connect.

---

## Whoop

### Easiest: a connector from the AI's directory

Third-party connectors in the Claude directory support Whoop through Whoop's official sign-in. Search for "Whoop" and show what is there. Same third-party rules as above.

### Advanced: the official Whoop API

Whoop has a public developer platform. Anyone with a Whoop account can sign in to the developer dashboard and create an app. [13] Access uses the standard sign-in flow (OAuth), and the data is read-only: recovery (including HRV and resting heart rate), sleep, daily strain, workouts and body measurements. [14] Community MCP servers built on it exist, but they need the user to create their own developer app, so this is for technical users only.

To disconnect: remove the connector or server, and revoke the app in the Whoop account.

### Always works

Screenshot of the Whoop recovery and strain screens, or manual logging.

---

## Oura

### Easiest: a connector from the AI's directory

Third-party connectors support Oura through Oura's official sign-in. Search for "Oura" and show what is there.

### Advanced: the official Oura API

Oura's API (version 2) now uses the standard sign-in flow (OAuth). Its documentation marks the older personal access tokens as deprecated, so community servers that ask for a personal token may stop working. [15] Prefer a connector.

To disconnect: remove the connector, and revoke access in the Oura account settings.

### Always works

Screenshot of the Oura sleep and readiness screens, or manual logging.

---

## Fitbit and Pixel Watch

Big change in 2026: the old Fitbit Web API was switched off on 2 November 2026. Its replacement is the Google Health API, and all its data scopes need a Google privacy and security review, so a hobby server is not practical. [16] The Fitbit app itself was renamed the Google Health app in May 2026, and users must use a Google account. [17][18]

What to tell users:
- **Any tool or MCP server that uses the old Fitbit API no longer works.** Do not suggest one.
- **On Android:** turn on sync from the Google Health app to Health Connect, then use the AI's Health Connect link (Claude, US) if available. Keep `devices: ["fitbit"]` and set `data_path: "builtin_health"`.
- **On iPhone:** if the Google Health app syncs to Apple Health on their phone, the Apple Health paths above apply.
- **Connectors:** some third-party connectors list "Google Health" as a source. Search the directory.
- Otherwise, screenshots or manual logging.

Google's own Health Coach (inside the Google Health app, paid Premium) is a separate product. It does not plug into this skill.

---

## Manual logging (no device)

This is a full option, not a fallback. The tracker logs sets, reps, RPE, bodyweight, cardio minutes, energy, sleep hours and notes. Tell the user plainly: "No watch is needed. If you ever want heart rate or sleep in your reviews, type them into the notes or send a screenshot."

---

## Sources

Checked on 2026-12-15. Vendor guides are marked, because they sell a competing product.

1. Garmin, Personal API key: https://developer.garmin.com/gc-developer-program/personal/personal-api/
2. Garmin Rumors, "Garmin Revamps Its Connect Developer API With Personal, Starter, and Enterprise Access" (21 Oct 2026): https://garminrumors.com/garmin-connect-developer-program-personal-starter-enterprise/
3. athletedata, "Best Fitness MCP Servers (2026)" (vendor guide): https://www.athletedata.health/guides/best-fitness-mcp-servers
4. Shape, "How to Use the Garmin Personal API with Claude and ChatGPT" (vendor guide): https://shapecalendar.com/guides/garmin-personal-api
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
