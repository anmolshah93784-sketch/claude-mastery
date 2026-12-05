# Stack picker — verified tool catalog

Organized by *what you need*, not by hype. Every entry below was verified
against the live web on **2026-07-03** (existence, ownership, activity,
approximate stars). Canonical URLs are given — four projects from the source
list have moved, and stale URLs are a supply-chain risk (rename redirects
break, and freed names can be re-registered by squatters). Star counts drift;
treat them as order-of-magnitude.

## Run LLMs locally / serve models

| Tool | Use when | Notes |
|---|---|---|
| [ollama/ollama](https://github.com/ollama/ollama) (~175k★) | You want to download and run open models locally with one command | The default local-LLM runner; frequent releases |
| [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) (~119k★) | You need bare-metal C/C++ inference, quantization, edge/embedded | **Moved** from `ggerganov/llama.cpp` — use the ggml-org URL |
| [vllm-project/vllm](https://github.com/vllm-project/vllm) (~85k★) | You're serving LLMs at scale (throughput, batching, production APIs) | The standard high-throughput serving engine |

## Build LLM apps / frameworks

| Tool | Use when | Notes |
|---|---|---|
| [langchain-ai/langchain](https://github.com/langchain-ai/langchain) (~141k★) | General LLM app/agent framework, huge integration ecosystem | Now branded "agent engineering platform" (LangChain/LangGraph) |
| [run-llama/llama_index](https://github.com/run-llama/llama_index) (~51k★) | Data-centric LLM apps: connectors, indexing, retrieval | Repositioned toward document agents/parsing + RAG |
| [langgenius/dify](https://github.com/langgenius/dify) (~147k★) | Low-code platform: visual workflows + RAG + agents, self-hostable | Good when you want a product, not a library |
| [langflow-ai/langflow](https://github.com/langflow-ai/langflow) (~151k★) | Visual flow builder; export as APIs or MCP servers | Link exactly `langflow-ai` — lookalike owners exist |

## RAG / document pipelines

| Tool | Use when | Notes |
|---|---|---|
| [infiniflow/ragflow](https://github.com/infiniflow/ragflow) (~84k★) | Turnkey RAG engine with agent capabilities | Very active |
| [microsoft/markitdown](https://github.com/microsoft/markitdown) (~162k★) | Converting PDF/Office/HTML/audio into Markdown for LLM pipelines | Install only the official `markitdown` PyPI package (typosquat target) |
| [firecrawl/firecrawl](https://github.com/firecrawl/firecrawl) (~143k★) | Crawling/scraping websites into clean Markdown or structured data | **Moved** from `mendableai/firecrawl` (org no longer exists) — use the new URL |

## Agents & multi-agent frameworks

| Tool | Use when | Notes |
|---|---|---|
| [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) (~55k★) | Role-based agent crews in Python | Canonical URL is the org, not `joaomdmoura/` |
| [microsoft/autogen](https://github.com/microsoft/autogen) (~59k★) | — prefer the successor | **Maintenance mode**; Microsoft directs new projects to [microsoft/agent-framework](https://github.com/microsoft/agent-framework) |
| [FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT) (~69k★) | "AI software company" role-play: requirement → design → code | **Moved** from `geekan/MetaGPT` |
| [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) (~90k★) | Reference design for a multi-agent trading firm (LangGraph) | Research-only per its own README — not financial advice |
| [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python) | Building custom agents on Claude | Official SDK; pairs with Claude Code |

## Browser automation & web data for agents

| Tool | Use when | Notes |
|---|---|---|
| [browser-use/browser-use](https://github.com/browser-use/browser-use) (~102k★) | Python agents that drive a real browser | Sandbox it — it's a powerful automation surface |
| [browserbase/stagehand](https://github.com/browserbase/stagehand) (~23k★) | TS/JS browser agents mixing natural language + code (`act()`/`agent()`) | Standalone, but designed to pair with Browserbase's paid cloud |

## Memory for AI apps

| Tool | Use when | Notes |
|---|---|---|
| [mem0ai/mem0](https://github.com/mem0ai/mem0) (~60k★) | Persistent user/session memory as a library or server | YC-backed, active |
| [supermemoryai/supermemory](https://github.com/supermemoryai/supermemory) (~28k★) | Memory + context engine with connectors (Drive, Gmail, Notion) and an MCP server | Benchmark "#1" claims are self-reported |

For Claude Code session memory specifically, see `claude-code-setup.md`.

## Chat UIs & media generation

| Tool | Use when | Notes |
|---|---|---|
| [open-webui/open-webui](https://github.com/open-webui/open-webui) (~144k★) | Self-hosted chat UI over Ollama/OpenAI-compatible APIs, offline-capable | License is a custom "Open WebUI License" with branding restrictions — matters if you redistribute/white-label |
| [lobehub/lobehub](https://github.com/lobehub/lobehub) (~79k★) | Agent platform (formerly Lobe Chat, an AI chat framework) | **Renamed & repivoted** from `lobehub/lobe-chat`; beware unaffiliated forks squatting the old name |
| [comfyanonymous/ComfyUI](https://github.com/comfyanonymous/ComfyUI) (~119k★) | Node-based diffusion/image-video generation pipelines | Canonical core repo (Comfy-Org hosts frontend/desktop) |

## ML foundations & model orgs

| Tool | Use when | Notes |
|---|---|---|
| [huggingface/transformers](https://github.com/huggingface/transformers) (~162k★) | Model definitions across text/vision/audio; 1M+ checkpoints | The hub of open ML |
| [karpathy/nanoGPT](https://github.com/karpathy/nanoGPT) (~60k★) | *Learning* how GPT training works (~300-line loop) | **Deprecated by its author (Nov 2025)** — successor is [karpathy/nanochat](https://github.com/karpathy/nanochat) |
| [deepseek-ai](https://github.com/deepseek-ai) (org) | DeepSeek model releases + infra (FlashMLA, 3FS, DeepEP, DeepGEMM) | This is an org page, not a repo — pick the specific repo you need |

## Automation & integrations

| Tool | Use when | Notes |
|---|---|---|
| [n8n-io/n8n](https://github.com/n8n-io/n8n) (~195k★) | Visual workflow automation, 400+ integrations, self-hostable | "Fair-code" (Sustainable Use License), **not** OSI open source — check before commercial embedding |
| [public-apis/public-apis](https://github.com/public-apis/public-apis) (~446k★) | Finding a free API for a feature | Community-curated list |
| [github/gitignore](https://github.com/github/gitignore) (~175k★) | Bootstrapping `.gitignore` for any stack | Official GitHub templates |

## Coding agents (beyond Claude Code)

| Tool | Use when | Notes |
|---|---|---|
| [Aider-AI/aider](https://github.com/Aider-AI/aider) (~47k★) | Terminal AI pair-programming with git integration | Legitimate but maintenance has slowed (last release Aug 2025, ~1.7k open issues) |
| [openclaw/openclaw](https://github.com/openclaw/openclaw) (~382k★) | Self-hosted personal AI assistant reachable over WhatsApp/Telegram/Slack | ⚠️ Renamed twice (Clawdbot → Moltbot → OpenClaw), which spawned typosquats and crypto scams — install **only** from this exact URL. It calls cloud LLM APIs ("local" = where the gateway runs) and grants an LLM broad shell/messaging access: real prompt-injection and exposed-instance risk. Harden before exposing. |

## Security, OSINT & AI safety tooling

| Tool | Use when | Notes |
|---|---|---|
| [anthropics/claude-code-security-review](https://github.com/anthropics/claude-code-security-review) | AI security review of PR diffs in CI | Official GitHub Action; `/security-review` is also built into Claude Code |
| [perplexityai/bumblebee](https://github.com/perplexityai/bumblebee) (~4.7k★) | Read-only scan of dev machines for exposure to known supply-chain compromises (npm, PyPI, MCP servers, agent skills…) | Genuine Perplexity org (domain-verified). Don't confuse with `perplexity-ai` (hyphenated, unrelated) or `elixir-nx/bumblebee` (Elixir ML library) |
| [soxoj/maigret](https://github.com/soxoj/maigret) (~35k★) | OSINT dossier by username across ~3000 sites | Use lawfully and ethically |
| [ifixai-ai/iFixAi](https://github.com/ifixai-ai/iFixAi) (~632★) | Behavioral misalignment diagnostics for AI agents | ⚠️ Real and active, but a tiny-adoption outlier (~632★) from a small org, likely self-promoted into viral lists; it's *not* a certification (its own docs say so). Vet before running with your API keys |

## Self-hosting

| Tool | Use when | Notes |
|---|---|---|
| [awesome-selfhosted/awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted) (~302k★) | Finding a self-hostable alternative to a SaaS | Browsable at awesome-selfhosted.net |

## Decision cheatsheet

- **"I want a chatbot over my docs"** → ollama (local model) or Claude API + ragflow *or* llama_index; markitdown/firecrawl for ingestion.
- **"I want agents that do tasks"** → Claude Agent SDK or crewAI; browser-use/stagehand for web tasks; mem0 for memory.
- **"I want a no/low-code AI product"** → dify or langflow; n8n for glue automation.
- **"I want to serve an open model in prod"** → vLLM behind your API; open-webui if you need a UI.
- **"I want to learn how it works"** → nanochat (not nanoGPT), build-your-own-x (see `learning-resources.md`).
