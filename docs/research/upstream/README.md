# Upstream prompt skills

Complete source snapshots of five public prompt-engineering skills,
vendored so this plugin can absorb their techniques without making them
compete for automatic discovery. Live behavior stays on
`skills/prompt-runtime/`, `skills/prompt-optimizer/`, and
`skills/prompt-engineering/`. Family overlays stay in
`references/models/`.

Fetched 2026-09-08. Trees are snapshots, not git submodules. Upstream
installers, JavaScript supervisors, and large Autoprompt banner assets
were omitted; every markdown document, license, and contract file is
here.

## Inventory

| Upstream | License | Snapshot | What this plugin took |
|---|---|---|---|
| [severity1/claude-code-prompt-improver](https://github.com/severity1/claude-code-prompt-improver) | MIT (Copyright 2025 severity1) | `claude-code-prompt-improver/` | Research-first, grounded question packets before asking |
| [Apeironics/prompt-refine-skill](https://github.com/Apeironics/prompt-refine-skill) | MIT (Copyright 2026 Li-Bailiang) | `prompt-refine-skill/` | Intervention scale (none / light / normal / strong); extra family overlays |
| [Spielewoy/autoprompt-skill](https://github.com/Spielewoy/autoprompt-skill) | MIT (Copyright 2026 Spielewoy) | `autoprompt-skill/` | Useful-first roadmap, independent review, compact pointer briefs — doctrine only. The `ap-*` fleet and Node supervisors are not installed |
| [Majkey25/prompt-engineering-skill](https://github.com/Majkey25/prompt-engineering-skill) | MIT (Copyright 2026 Matěj Teplý) | `prompt-engineering-skill/` | Prompt-type router, C0/C1/C2 evidence ceiling, quality checklist, eval helper |
| [Hashaam101/prompt-optimizer](https://github.com/Hashaam101/prompt-optimizer) | No license file in the upstream tree | `prompt-optimizer/` | Silent-execute vs show-the-prompt split; decompose / structure / diagnostic-depth principles |

The Hashaam101 tree had no `LICENSE` at fetch time. Its principles are
rewritten into `skills/prompt-optimizer/`; the snapshot is kept for
attribution. Do not treat that snapshot as licensed for redistribution
beyond fair-use documentation.

## Why these are not first-class auto skills

This plugin's automatic surface is one skill (`prompt-runtime`) because
the host listing is capped and extra auto-invocable skills steal
activation from fragments. Upstream skills that auto-rewrite every
prompt, bind to the executing model by name, or ship a second
orchestrator would undo that design. Manual `/prompt-engineering` is
the one new command: the user asked to *author or audit a prompt*, not
to run a task.

MIT copyright notices from the four licensed trees are preserved inside
each snapshot. A copy of those notices in this file satisfies the
license condition for the rewritten excerpts in the live skills.
