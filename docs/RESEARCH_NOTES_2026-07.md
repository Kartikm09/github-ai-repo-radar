# Research Notes: April-July 2026

## Scope

Theme selection combined a 2026-04-28 through 2026-07-27 public-discussion scan with direct technical-source review. Repository inclusion and scores came only from reproducible GitHub API and endpoint evidence.

The discussion scan collected 123 evidence items across GitHub, Hacker News, LinkedIn, Reddit, YouTube, TikTok, Instagram, Threads, and Pinterest. These sources were used to identify vocabulary and recurring engineering needs, not to validate repository functionality.

## Recurring Signals

1. Agent Skills and MCP make reusable tool instructions valuable, but also create a supply-chain and permission-review problem.
2. Coding-agent workflows increasingly need inspectable tool calls, explicit approvals, and deterministic evaluation artifacts.
3. Low-code agent systems need operational reliability, retries, idempotency, and auditability beyond a successful demo.
4. High-stakes domain systems need citation provenance, quote fidelity, abstention, and human-review paths.

## Direct Sources

- [GitHub Docs: About Agent Skills](https://docs.github.com/en/copilot/concepts/agents/about-agent-skills)
- [OpenAI Codex discussion: Agent Skills ecosystem feedback](https://github.com/openai/codex/discussions/16329)
- [LawGlance open-source legal RAG project](https://github.com/lawglance/lawglance)
- [NyayaAI legal reasoning evaluation paper](https://arxiv.org/abs/2605.10155)
- [Parthenon agent evaluation paper](https://arxiv.org/abs/2606.04602)
- [Mozilla 0din research coverage on repository-mediated coding-agent risk](https://www.tomshardware.com/tech-industry/cyber-security/ai-coding-agents-can-be-tricked-into-installing-malware-via-clean-github-repositories-mozillas-0din-team-shows-how-claude-code-can-be-exploited-by-its-own-helpfulness)
- [Suzie Law public legal AI page](https://suzielaw.com/)
- [doc.haus public document-intelligence page](https://doc.haus/)

## Resulting Portfolio Decision

The research and a five-advisor strategy review converged on one narrative: **systems that make AI agents inspectable, secure, and verifiable**. That led to three distinct projects: this evidence radar, a static Agent Skill/MCP supply-chain auditor, and a synthetic legal-citation verification lab.

## Limitations

Public discussion samples overrepresent English-language and highly engaged communities. Platform engagement is not comparable across sources. Search APIs and recommendation systems introduce unknown ranking bias. No social post or video was treated as proof that a repository works.
