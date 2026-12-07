<picture><source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg"><img src="assets/banner-light.svg" alt="Roman Varnava. Green-check deliverer" width="100%"></picture>

A swarm of Claude Code sessions writes a fair share of my code these days. I spend the evenings on the tools that keep it in line: a guard that freezes an MCP server when its tools change, memory an agent can suggest but never write, and a task contract where done means the checks passed.

<p><a href="https://romavarnava.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-site-dark.svg"><img src="assets/btn-site-light.svg" alt="Website: romavarnava.com" width="32%"></picture></a>
<a href="https://linkedin.com/in/romanvarnava"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-linkedin-dark.svg"><img src="assets/btn-linkedin-light.svg" alt="LinkedIn: linkedin.com/in/romanvarnava" width="32%"></picture></a>
<a href="https://t.me/romavarnava"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-telegram-dark.svg"><img src="assets/btn-telegram-light.svg" alt="Telegram: @romavarnava" width="32%"></picture></a></p>

## What I'm building

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/pipes-dark.svg"><img src="assets/pipes-light.svg" alt="Isometric pixel-art boiler room: an agent connects through the mcpwarden guard to an MCP server; horde splits work into three session lines that share the engram memory tank; a models line runs through tokencounter and the gpuwarden valve to a GPU." width="100%"></picture>

### Keeping coding agents in line

- 🐜 **[horde](https://github.com/greenclaw/horde)**: runs my swarm of Claude Code sessions. Every task gets a brief and an owner, and a hook checks the report before anyone may call it done.
- 🛡️ **[mcpwarden](https://github.com/greenclaw/mcpwarden)**: sits between an agent and an MCP server I don't fully trust. Pins every tool definition and goes quiet the moment one changes.
- 🧠 **[engram](https://github.com/greenclaw/engram)**: git-native memory for Claude Code. Agents propose notes, a human decides what stays.
- 🔒 **claude-managed-settings** (local): Claude Code policy installed as root, so an agent can't quietly loosen its own hooks.

### Running models

- 🖥️ **[gpuwarden](https://github.com/greenclaw/gpuwarden)**: schedules rented RunPod GPUs and makes sure they are really gone every evening. Also checks that self-hosted vLLM serves what it claims.
- 🧮 **[tokencounter](https://github.com/greenclaw/tokencounter)**: offline token counts and cost estimates for each model.

### Side projects

- 📱 **Scaffly** (private): describe a screen in words, get an Expo app back. Built solo, billing included.
- ⚡ **cachebee** (private): a Rust cache for Python, chasing nanoseconds against four other libraries.
- 📉 **ai-capex-monitor** (private): an Elixir service that watches the AI-infrastructure spending boom for the first cracks and pings me on Telegram.

## Let's work together

I'm open to project work and technical audits, a full-time role, or starting something new together. If you're building with LLMs or agents, write me on [Telegram](https://t.me/romavarnava) or [LinkedIn](https://linkedin.com/in/romanvarnava).
