# Verification report — the "50 useful GitHub repos" list

**Date:** 2026-07-03. **Method:** 14 parallel research agents fetched every
claimed URL (GitHub page/API + web search fallback) and deep-read the five
headline resources. Verdicts: `verified` (exists at claimed URL, claim
accurate), `renamed_or_moved` (real project, new canonical home),
`misattributed`, `not_found`, `suspicious`.

**Bottom line:** the list is legitimate — no fake or typosquatted repos.
46/46 unique entries resolved to real projects (3 entries were duplicates).
But 4 repos have moved (stale URLs are a supply-chain risk), 2 are
deprecated/maintenance-mode, and several one-liners needed correction. The
headline pitches contain marketing puffery worth knowing about.

## Corrections you should apply when citing this list

| Listed as | Reality |
|---|---|
| `geekan/MetaGPT` | Moved → [FoundationAgents/MetaGPT](https://github.com/FoundationAgents/MetaGPT) |
| `mendableai/firecrawl` | Moved → [firecrawl/firecrawl](https://github.com/firecrawl/firecrawl); the `mendableai` org no longer exists (redirect could be hijacked if the name is re-registered) |
| `ggerganov/llama.cpp` | Moved → [ggml-org/llama.cpp](https://github.com/ggml-org/llama.cpp) |
| `lobehub/lobe-chat` | Renamed → [lobehub/lobehub](https://github.com/lobehub/lobehub) and repivoted from chat UI to agent platform; unaffiliated forks squat the old name |
| `microsoft/autogen` "multi-agent framework" | In **maintenance mode**; Microsoft directs new work to [microsoft/agent-framework](https://github.com/microsoft/agent-framework) |
| `karpathy/nanoGPT` "minimal GPT training" | Declared **deprecated** by Karpathy (Nov 2025); successor is [karpathy/nanochat](https://github.com/karpathy/nanochat) |
| `deepseek-ai` | An org page, not a repo — link a specific repo |
| `openclaw/openclaw` "local AI assistant" | Real (~382k★) but "local" means self-hosted gateway — it calls cloud LLM APIs. Renamed twice (Clawdbot→Moltbot→OpenClaw); many typosquats/crypto scams trade on the names. Broad shell/messaging access ⇒ real prompt-injection and exposed-instance risk |
| `ifixai-ai/iFixAI` "AI misalignment testing" | Real and active but **~632 stars** — a self-promotion-shaped outlier among 100k★+ repos; not a certification (its own docs say so); vet before running with API keys |
| `perplexityai/bumblebee` | Genuine Perplexity security tool (~4.7k★, domain-verified org). Don't confuse with unrelated `perplexity-ai` (hyphen) or `elixir-nx/bumblebee` |
| `aider` | Legitimate but maintenance has slowed (last release Aug 2025, ~1.7k open issues) |
| `n8n` | "Fair-code" Sustainable Use License, not OSI open source |
| `open-webui` | Custom license with branding restrictions (not plain BSD-3) |

## The five headline resources

### hesreallyhim/awesome-claude-code (~48k★)
Real, active, the flagship community awesome-list for Claude Code. The pitch
("canonical playbook used by engineers across FAANG, OpenAI, and Anthropic")
is **unverifiable puffery** — it's a link directory curated by one pseudonymous
person, with self-submitted entries and no formal review. Its per-entry
editorial notes are the real value. The classic canon (commands, CLAUDE.md
files, hooks) is frozen in `README_ALTERNATIVES/README_CLASSIC.md`; the 2026
front page deliberately features newer, less-proven resources.

### addyosmani/agent-skills
Real, genuinely by Addy Osmani. The "30K+ stars" claim is *stale-low*: ~68.6k
as of 2026-07-03 (created 2026-02-15). 24 lifecycle skills + 8 commands +
4 personas + 7 checklists. "Production-grade" means production *practices
encoded as prompts*, not benchmarked results.

### rohitg00/pro-workflow (~2.6k★)
Real and substantive (SQLite memory, 35 skills, 38 hook scripts, MIT), not an
empty shell. Moderate self-promotion: stale marketing copy, unverifiable
performance claims, funnels to the author's own SkillKit/marketplace; author
is a DevRel influencer, so stars partly reflect audience reach. Best used as a
source of hook implementations and memory patterns to crib.

### ComposioHQ/awesome-claude-skills (~67k★)
Real and useful taxonomy + ~38 actual skills in-repo, **but** heavily
Composio lead-gen: the entire 78-entry "App Automation via Composio" section
links to directories that don't exist (verified 404 — about half the list),
the headline "1000+ skills" claim covers ~150 listed, its API example is wrong
(no top-level `skills=[]` parameter; cites a deprecated model), and it was
~6 weeks stale at check time.

### Notion page "6 Claude Code Plugins That Replace a Whole Dev Team"
Anonymous, unbylined listicle (May 2026) with clickbait framing and
unverifiable anecdotes — but all six tools check out: obra/superpowers
(~245k★), Anthropic frontend-design + code-review (claude-plugins-official),
anthropics/claude-code-security-review (~5.4k★), thedotmack/claude-mem
(~86k★), garrytan/gstack (~119k★). Its Plan/Build/Ship stacking model and
recommended workflows are sound and are incorporated into
`claude-code-setup.md`. Sloppy taxonomy ("6 plugins" includes a built-in
command and a git-cloned skills folder). The shared URL carried tracking
tokens (mcp_token, fbclid) — strip such parameters before resharing links.

## Full verdict table (46 unique entries)

| Repo (canonical link) | Stars | Verdict |
|---|---|---|
| [iFixAi](https://github.com/ifixai-ai/iFixAi) | ~632 | verified |
| [public-apis](https://github.com/public-apis/public-apis) | ~446k | verified |
| [build-your-own-x](https://github.com/codecrafters-io/build-your-own-x) | ~522k | verified |
| [developer-roadmap](https://github.com/kamranahmedse/developer-roadmap) | ~359k | verified |
| [free-programming-books](https://github.com/EbookFoundation/free-programming-books) | ~391k | verified |
| [system-design-primer](https://github.com/donnemartin/system-design-primer) | ~356k | verified |
| [coding-interview-university](https://github.com/jwasham/coding-interview-university) | ~355k | verified |
| [the-art-of-command-line](https://github.com/jlevy/the-art-of-command-line) | ~161k | verified (dormant since 2024) |
| [project-based-learning](https://github.com/practical-tutorials/project-based-learning) | ~272k | verified |
| [You-Dont-Know-JS](https://github.com/getify/You-Dont-Know-JS) | ~185k | verified (2nd ed. incomplete) |
| [the-book-of-secret-knowledge](https://github.com/trimstray/the-book-of-secret-knowledge) | ~231k | verified |
| [tech-interview-handbook](https://github.com/yangshun/tech-interview-handbook) | ~141k | verified |
| [awesome-selfhosted](https://github.com/awesome-selfhosted/awesome-selfhosted) | ~302k | verified |
| [javascript-algorithms](https://github.com/trekhleb/javascript-algorithms) | ~196k | verified |
| [30-seconds-of-code](https://github.com/Chalarangelo/30-seconds-of-code) | ~128k | verified (pivoted to articles) |
| [github/gitignore](https://github.com/github/gitignore) | ~175k | verified |
| [ollama](https://github.com/ollama/ollama) | ~175k | verified |
| [langchain](https://github.com/langchain-ai/langchain) | ~141k | verified |
| [n8n](https://github.com/n8n-io/n8n) | ~195k | verified (fair-code license) |
| [openclaw](https://github.com/openclaw/openclaw) | ~382k | verified (see security caveats) |
| [dify](https://github.com/langgenius/dify) | ~147k | verified |
| [langflow](https://github.com/langflow-ai/langflow) | ~151k | verified |
| [mem0](https://github.com/mem0ai/mem0) | ~60k | verified |
| [browser-use](https://github.com/browser-use/browser-use) | ~102k | verified |
| [crewAI](https://github.com/crewAIInc/crewAI) | ~55k | verified |
| [MetaGPT](https://github.com/FoundationAgents/MetaGPT) | ~69k | **renamed_or_moved** |
| [AutoGen](https://github.com/microsoft/autogen) | ~59k | verified (maintenance mode) |
| [aider](https://github.com/Aider-AI/aider) | ~47k | verified (slowed maintenance) |
| [MarkItDown](https://github.com/microsoft/markitdown) | ~162k | verified |
| [Open WebUI](https://github.com/open-webui/open-webui) | ~144k | verified (custom license) |
| [maigret](https://github.com/soxoj/maigret) | ~35k | verified |
| [TradingAgents](https://github.com/TauricResearch/TradingAgents) | ~90k | verified (research-only) |
| [stagehand](https://github.com/browserbase/stagehand) | ~23k | verified |
| [firecrawl](https://github.com/firecrawl/firecrawl) | ~143k | **renamed_or_moved** |
| [transformers](https://github.com/huggingface/transformers) | ~162k | verified |
| [vllm](https://github.com/vllm-project/vllm) | ~85k | verified |
| [llama.cpp](https://github.com/ggml-org/llama.cpp) | ~119k | **renamed_or_moved** |
| [llama_index](https://github.com/run-llama/llama_index) | ~51k | verified |
| [nanoGPT](https://github.com/karpathy/nanoGPT) | ~60k | verified (**deprecated** → nanochat) |
| [ragflow](https://github.com/infiniflow/ragflow) | ~84k | verified |
| [supermemory](https://github.com/supermemoryai/supermemory) | ~28k | verified |
| [bumblebee](https://github.com/perplexityai/bumblebee) | ~4.7k | verified |
| [ComfyUI](https://github.com/comfyanonymous/ComfyUI) | ~119k | verified |
| [deepseek-ai (org)](https://github.com/deepseek-ai) | n/a | verified (org, not repo) |
| [lobehub (ex lobe-chat)](https://github.com/lobehub/lobehub) | ~79k | **renamed_or_moved** |
| [freeCodeCamp](https://github.com/freeCodeCamp/freeCodeCamp) | ~451k | verified |

Entries 48–50 of the original list were duplicates of 7, 18, and 19.
