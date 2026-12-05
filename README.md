# Roman Varnava

Founding engineer, 10+ years building high-throughput systems across live streaming, ad tech and compliance, the last 4 in AI/ML infrastructure. Hired and grew an engineering team from zero behind a multi-tenant platform used by customers in 4 countries, shipped as SaaS and on-premises. I own the full path from architecture and inference serving to LLM application quality under CI.

Antalya, Turkey (remote) · [romavarnava.com](https://romavarnava.com) · [LinkedIn](https://linkedin.com/in/romanvarnava) · Telegram @romavarnava

## AI / LLM infrastructure and inference

- [**gpuwarden**](https://github.com/greenclaw/gpuwarden): scheduler for rented RunPod GPUs that tears pods down every evening and reports success only after verifying they are gone; also renders and verifies vLLM serving on GPUs you own. Python, MIT.
- [**engram**](https://github.com/greenclaw/engram): git-native memory for Claude Code agents: local semantic recall (ONNX embedder, no database) and an LLM curator that proposes diffs behind a human gate. Python, Apache-2.0.
- **cachebee** (private): Rust (pyo3) S3-FIFO cache for Python, benchmarked against four competing libraries on speed, memory per entry and hit rate. Experiment.
- **Local inference lab** (private notes): oMLX vs llama.cpp with multi-token prediction on one fixed prompt; the winner decodes at 119.5 vs 78.3 tok/s.
- **Scaffly** (private): Claude-powered SaaS that turns text descriptions into Expo mobile projects; billing, credits and analytics funnel; solo build.

## Agent tooling and safety

- **horde** (private): delegation framework for parallel Claude Code sessions: briefs, stage owners, machine-checked reports. Go.
- [**mcpwarden**](https://github.com/greenclaw/mcpwarden): local guard that pins a remote MCP server's tool definitions and quarantines it on drift. Go.
- **claude-managed-settings** (local, not on GitHub): root-owned Claude Code policy, so an agent cannot weaken its own hooks or MCP pins.
- **claude-bench** (private): benchmark that A/B-tests Claude Code setups over repeated runs, with a calibrated review-gate threshold. Python.

## Developer tools

- [**tokencounter**](https://github.com/greenclaw/tokencounter): offline token counts and cost estimates per LLM model. Python.
- **secret** (private): macOS keychain secret manager that injects only the requested secrets into a command. Go.

## Other

- **ai-capex-monitor** (private): Elixir/OTP monitor for signs of a reversal in the AI infrastructure investment cycle, with Telegram alerts.
- **romavarnava.com**: personal blog (Astro on Cloudflare Workers); the repo is private.

## Open-source contributions

- [cachebox](https://github.com/greenclaw/cachebox) (fork): 29 commits to a Rust caching library for Python, including an O(1) random pick for random-replacement eviction and Rust unit tests under Miri in CI.
