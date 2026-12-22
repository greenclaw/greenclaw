<!-- You found the boiler room. The steam is still in the pipes:
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg"><img src="assets/banner-light.svg" alt="Roman Varnava. Steampower for LLMs" width="100%"></picture>
-->

# Roman Varnava

*Steampower for LLMs*

Hi there 👋

I build the load-bearing parts of AI products: self-hosted inference, evals that gate every release, guardrails that let coding agents ship production code.

[romavarnava.com](https://romavarnava.com) · [LinkedIn](https://linkedin.com/in/romanvarnava) · [Telegram @romavarnava](https://t.me/romavarnava)

<!--
<p><a href="https://romavarnava.com"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-site-dark.svg"><img src="assets/btn-site-light.svg" alt="Website: romavarnava.com" width="32%"></picture></a>
<a href="https://linkedin.com/in/romanvarnava"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-linkedin-dark.svg"><img src="assets/btn-linkedin-light.svg" alt="LinkedIn: linkedin.com/in/romanvarnava" width="32%"></picture></a>
<a href="https://t.me/romavarnava"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/btn-telegram-dark.svg"><img src="assets/btn-telegram-light.svg" alt="Telegram: @romavarnava" width="32%"></picture></a></p>
-->

## What I'm building

<!--
<picture><source media="(prefers-color-scheme: dark)" srcset="assets/pipes-dark.svg"><img src="assets/pipes-light.svg" alt="Isometric pixel-art boiler room: an agent connects through the mcpwarden guard to an MCP server; horde splits work into three session lines that share the cogscribe memory tank; a models line runs through tokencounter and the gpuwarden valve to a GPU." width="100%"></picture>
-->

### Agent infrastructure

The controls my own agent swarm runs on: contracts, guards, memory, policy.

- 🐜 **[horde](https://github.com/greenclaw/horde)**: runs parallel Claude Code sessions under a task contract. A task is done only when its checks pass.
- 🛡️ **[mcpwarden](https://github.com/greenclaw/mcpwarden)**: pins MCP tool definitions and quarantines a server the moment they drift.
- 🧠 **[cogscribe](https://github.com/greenclaw/cogscribe)**: git-native memory for Claude Code: markdown notes recalled on every prompt by a local index, no service. A write guard blocks notes that would break recall, past rejections resurface, a sweep flags stale notes. Next: upkeep without a human approval step.
- 🔒 **claude-managed-settings** (local): root-owned policy, so an agent can't loosen its own guardrails.

### Inference ops

- 🖥️ **[gpuwarden](https://github.com/greenclaw/gpuwarden)**: schedules rented GPUs and verifies that self-hosted vLLM serves what it claims.
- 🧮 **[tokencounter](https://github.com/greenclaw/tokencounter)**: offline token counts and cost estimates per model.

### Research

- 📚 **[wiki-skill](https://github.com/greenclaw/wiki-skill)**: a harness for WikiSkill (Tang et al., [arXiv:2608.27454](https://arxiv.org/abs/2608.27454)): Claude Code agents evolve their own skills, and a change stays only if the validation score improves. On SpreadsheetBench it lifts Sonnet from 24.6% to 90.4% on 280 test tasks.

## Writing

- [Five line items in an LLM budget on a single GPU](https://romavarnava.com/blog/llm-budget-single-gpu/): four you can estimate up front, and concurrency, which only a measurement on the real card gives you.
- [Is it no longer possible to hide AI content?](https://romavarnava.com/blog/ai-text-watermarking/): how text watermarking works, what it survives, and why a detected mark is a probability, never a verdict.

## Open source

- **[cachebox](https://github.com/awolverp/cachebox/pulls?q=is%3Apr+author%3Agreenclaw+is%3Amerged)** (Rust caching library for Python): 12 merged PRs: indexed-heap LFU, O(1) random eviction, lock-ordering and race fixes, Rust tests under Miri in CI.
- **[DeepEval](https://github.com/confident-ai/deepeval/pull/3742)** (LLM evaluation framework): Python 3.14 support in tracing.
- **[keycloak-config-cli](https://github.com/adorsys/keycloak-config-cli/pull/1885)** (Keycloak configuration as code): co-authored Keycloak 26.8.2 support, including a fix for realm imports that failed with HTTP 403.

## Also

- 📱 **Scaffly**: turns a plain-language app idea into mobile screen designs. Built solo, billing included.

## Let's work together

I'm open to project work and technical audits, a full-time role, or starting something new together. If you're building with LLMs or agents, write me on [Telegram](https://t.me/romavarnava) or [LinkedIn](https://linkedin.com/in/romanvarnava).
