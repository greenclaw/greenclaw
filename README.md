<picture><source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg"><img src="assets/banner-light.svg" alt="Roman Varnava. Plumbing for LLMs." width="100%"></picture>

A swarm of Claude Code sessions writes a fair share of my code these days. I spend the evenings on the tools that keep it in line: a guard that freezes an MCP server when its tools change, memory an agent can suggest but never write, and a task contract where done means the checks passed.

<p><a href="https://romavarnava.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-site-dark.svg"><img src="assets/btn-site-light.svg" alt="Website: romavarnava.com" width="32%"></picture></a>
<a href="https://linkedin.com/in/romanvarnava"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-linkedin-dark.svg"><img src="assets/btn-linkedin-light.svg" alt="LinkedIn: linkedin.com/in/romanvarnava" width="32%"></picture></a>
<a href="https://t.me/romavarnava"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-telegram-dark.svg"><img src="assets/btn-telegram-light.svg" alt="Telegram: @romavarnava" width="32%"></picture></a></p>

## Open source

<p><a href="https://github.com/greenclaw/gpuwarden"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-gpuwarden-dark.svg"><img src="assets/card-gpuwarden-light.svg" alt="gpuwarden, public repo, Python, MIT: scheduler for rented RunPod GPUs with verified teardown every evening; also verifies self-hosted vLLM serving." width="49%"></picture></a>
<a href="https://github.com/greenclaw/engram"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-engram-dark.svg"><img src="assets/card-engram-light.svg" alt="engram, public repo, Python, Apache-2.0: git-native memory for Claude Code agents with local semantic recall and an LLM curator behind a human gate." width="49%"></picture></a>
<a href="https://github.com/greenclaw/mcpwarden"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-mcpwarden-dark.svg"><img src="assets/card-mcpwarden-light.svg" alt="mcpwarden, public repo, Go, Apache-2.0: local guard between an agent and an untrusted MCP server that pins tool definitions and quarantines on drift." width="49%"></picture></a>
<a href="https://github.com/greenclaw/tokencounter"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/card-tokencounter-dark.svg"><img src="assets/card-tokencounter-light.svg" alt="tokencounter, public repo, Python, MIT: offline token counts and cost estimates per LLM model." width="49%"></picture></a></p>

Also: [cachebox](https://github.com/greenclaw/cachebox) (fork), 29 commits to a Rust caching library for Python, including an O(1) random pick for random-replacement eviction and Rust unit tests under Miri in CI.

## Also on my desk

- **horde** (private): delegation framework for parallel Claude Code sessions: briefs, stage owners, machine-checked reports. Go.
- **claude-bench** (private): benchmark that A/B-tests Claude Code setups over repeated runs, with a calibrated review-gate threshold. Python.
- **claude-managed-settings** (local): root-owned Claude Code policy, so an agent cannot weaken its own hooks or MCP pins. Python, bash.
- **cachebee** (private): S3-FIFO cache for Python, benchmarked against four competing libraries on speed, memory per entry and hit rate. Rust, pyo3.
- **Local inference lab** (private notes): oMLX vs llama.cpp with multi-token prediction on one fixed prompt.
- **Scaffly** (private): Claude-powered SaaS that turns text descriptions into Expo mobile projects; billing, credits, analytics funnel; solo build.
- **ai-capex-monitor** (private): monitor for signs of a reversal in the AI infrastructure investment cycle, with Telegram alerts. Elixir/OTP.
- **secret** (private): macOS keychain secret manager that injects only the requested secrets into a command. Go.
- **[romavarnava.com](https://romavarnava.com)**: personal blog; the repo is private. Astro on Cloudflare Workers.

## Lessons I paid for

- A local model server got faster on every benchmark run, from 85 to 178 tokens a second. It was replaying its previous answer. Every run now gets a fresh server.
- About 94% of an agent's tokens are input, because the whole conversation goes back to the model on every tool call. Budget the prefill first.
- Put the wrong CUDA stack on a new Blackwell card and nothing crashes. The model answers with confident garbage, so check the output before you celebrate the speed.
