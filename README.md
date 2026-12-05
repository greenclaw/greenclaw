<picture><source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg"><img src="assets/banner-light.svg" alt="Roman Varnava. Founding engineer, AI/ML infrastructure: from inference serving to LLM quality." width="100%"></picture>

Founding engineer with 10+ years building high-throughput systems across live streaming, ad tech and compliance, the last 4 in AI/ML infrastructure. I hired and grew an engineering team from zero behind a multi-tenant platform used by customers in 4 countries, shipped as SaaS and on-premises. I own the full path from architecture and inference serving to LLM application quality under CI.

<p><a href="https://romavarnava.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-site-dark.svg"><img src="assets/btn-site-light.svg" alt="Website: romavarnava.com" width="32%"></picture></a>
<a href="https://linkedin.com/in/romanvarnava"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-linkedin-dark.svg"><img src="assets/btn-linkedin-light.svg" alt="LinkedIn: linkedin.com/in/romanvarnava" width="32%"></picture></a>
<a href="https://t.me/romavarnava"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-telegram-dark.svg"><img src="assets/btn-telegram-light.svg" alt="Telegram: @romavarnava" width="32%"></picture></a></p>

## In numbers

<picture><source media="(prefers-color-scheme: dark)" srcset="assets/numbers-dark.svg"><img src="assets/numbers-light.svg" alt="Selected numbers. One model call from about 1 s in Python to 1-2 ms on the ONNX C++ runtime. 200k+ requests per second on an RTB bidder and ML serving layer within a 50 ms bid round-trip. Automatic moderation decisions raised from 30% to 85% at a live-streaming app with 400M+ installs. Teams led: staff engineer of 4, lead of 3, then moderation team lead." width="100%"></picture>

## Open source

<p><a href="https://github.com/greenclaw/gpuwarden"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-gpuwarden-dark.svg"><img src="assets/card-gpuwarden-light.svg" alt="gpuwarden, public repo, Python, MIT: scheduler for rented RunPod GPUs with verified teardown every evening; also verifies self-hosted vLLM serving." width="49%"></picture></a>
<a href="https://github.com/greenclaw/engram"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-engram-dark.svg"><img src="assets/card-engram-light.svg" alt="engram, public repo, Python, Apache-2.0: git-native memory for Claude Code agents with local semantic recall and an LLM curator behind a human gate." width="49%"></picture></a>
<a href="https://github.com/greenclaw/mcpwarden"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-mcpwarden-dark.svg"><img src="assets/card-mcpwarden-light.svg" alt="mcpwarden, public repo, Go, Apache-2.0: local guard between an agent and an untrusted MCP server that pins tool definitions and quarantines on drift." width="49%"></picture></a>
<a href="https://github.com/greenclaw/tokencounter"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-tokencounter-dark.svg"><img src="assets/card-tokencounter-light.svg" alt="tokencounter, public repo, Python, MIT: offline token counts and cost estimates per LLM model." width="49%"></picture></a></p>

Also: [cachebox](https://github.com/greenclaw/cachebox) (fork), 29 commits to a Rust caching library for Python, including an O(1) random pick for random-replacement eviction and Rust unit tests under Miri in CI.

## Other projects

- **horde** (private): delegation framework for parallel Claude Code sessions: briefs, stage owners, machine-checked reports. Go.
- **claude-bench** (private): benchmark that A/B-tests Claude Code setups over repeated runs, with a calibrated review-gate threshold. Python.
- **claude-managed-settings** (local): root-owned Claude Code policy, so an agent cannot weaken its own hooks or MCP pins. Python, bash.
- **cachebee** (private): S3-FIFO cache for Python, benchmarked against four competing libraries on speed, memory per entry and hit rate. Rust, pyo3.
- **Local inference lab** (private notes): oMLX vs llama.cpp with multi-token prediction on one fixed prompt.
- **Scaffly** (private): Claude-powered SaaS that turns text descriptions into Expo mobile projects; billing, credits, analytics funnel; solo build.
- **ai-capex-monitor** (private): monitor for signs of a reversal in the AI infrastructure investment cycle, with Telegram alerts. Elixir/OTP.
- **secret** (private): macOS keychain secret manager that injects only the requested secrets into a command. Go.
- **[romavarnava.com](https://romavarnava.com)**: personal blog; the repo is private. Astro on Cloudflare Workers.

## Work

- **2025 to now, Compliance Control**: founding engineer on a multi-tenant compliance SaaS. Led a team of 4; built the AI audit assistant on self-hosted models, with LLM quality under CI.
- **2022 to 2024, Definitio (ad tech)**: senior software and ML engineer. Led a team of 3; designed the PyTorch ML serving platform behind an RTB auction.
- **2020 to 2022, Tango**: senior engineer, then team lead. Built the content-moderation backend team and its ML-assisted moderation for a live-streaming app with 400M+ installs.
