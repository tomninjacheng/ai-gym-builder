# AI Gym Builder

A personal gym coach for adults who lift. In one conversation of about 20 to 30 minutes, Claude builds you three things:

1. A live tracker page on your phone. You log each set there, see your progress charts, and leave notes for the coach.
2. A 4 to 8 week strength plan built from your answers, with your injury rules inside it.
3. A scheduled check-in that reads your logs, adjusts the plan, and tells you what changed and why.

To install it in Claude Code (version 2.1.275 or later), type:

```
/plugin install ai-gym-builder --marketplace tomninjacheng/ai-gym-builder
```

Then ask Claude: "Set up my gym coach."

The coach is not a doctor or a physio. It shows a disclaimer and asks you to type "I agree" before it asks anything personal. It runs a short health screen and stops for anyone under 18 or anyone who reports a warning sign such as chest pain. It never gives nutrition advice.

## What it stores and where

- **Your plan and logs** are saved on your tracker page. In the Claude app that is the page's own saved data, which only you can read or change. In Claude Code or Claude Desktop without saved pages, it is an HTML file on your computer.
- **What you tell it about yourself:** your goal, age range, training history, injuries and the movements to avoid, your training days, your gym, and your units. It never asks for your full name, date of birth, address, email, phone number or any password.
- **Device data** is read only if you connect a watch or health app, and only for training, cardio, sleep and resting heart rate. A built-in Apple Health or Health Connect link is read-only.

The plugin itself sends nothing to any server. It has no hooks and no MCP servers of its own.

## What it runs

- `scripts/validate_plan.py` checks every plan against the safety limits before it is saved. `scripts/fill_template.py` puts your plan into the tracker page. Both use the Python standard library only and do not use the network.
- `scripts/add_mcp_server.py` runs only if you are an advanced user and ask to connect a Garmin watch in Claude Desktop. It adds one entry to your Claude Desktop config, after making a backup. That entry uses `uvx` to run a community Garmin server ([Taxuspt/garmin_mcp](https://github.com/Taxuspt/garmin_mcp)), pinned to one commit and limited to read-only tools. A third party runs that server, and the coach warns you before you set it up.

## More

Full guide, screenshots and a live demo: [github.com/tomninjacheng/ai-gym-builder](https://github.com/tomninjacheng/ai-gym-builder). Report problems on the repo's issue page. Licence: MIT.
