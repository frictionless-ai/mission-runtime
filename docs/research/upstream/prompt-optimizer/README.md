# Prompt Optimizer

A [Claude Code](https://docs.anthropic.com/en/docs/claude-code) custom skill that automatically refines user prompts into structured, actionable versions before executing them.

## How It Works

### Mode 1: Silent Auto-Optimization (Default)

Every prompt you type is internally refined in Claude's reasoning before execution. You get better results without changing how you work — no extra steps, no visible changes.

**Example:** You type `fix the hero section` and Claude internally expands that into a structured investigation covering layout, responsiveness, animations, and content alignment — then immediately starts working.

### Mode 2: Explicit Prompt Output

Use `/optimize {prompt}`, or prefix your message with `optimize:` or `optimize prompt:` to see the refined prompt as text instead of executing it. Useful for reusing prompts or learning how to write better ones.

## Installation

Copy `SKILL.md` into your Claude Code custom skills directory:

```bash
# Global (available in all projects)
# Linux/macOS
cp SKILL.md ~/.claude/skills/prompt-optimizer.md

# Windows (PowerShell)
Copy-Item SKILL.md "$env:USERPROFILE\.claude\skills\prompt-optimizer.md"

# Windows (CMD)
copy SKILL.md "%USERPROFILE%\.claude\skills\prompt-optimizer.md"

# Project-level (available only in this project)
# Linux/macOS
cp SKILL.md .claude/skills/prompt-optimizer.md

# Windows (PowerShell)
Copy-Item SKILL.md .claude\skills\prompt-optimizer.md

# Windows (CMD)
copy SKILL.md .claude\skills\prompt-optimizer.md
```

## Usage

Once installed, the skill activates automatically on every prompt (Mode 1). No slash command needed.

To explicitly get an optimized prompt back as text:

```
/optimize fix the login page it's broken sometimes and also the signup has issues
```

Or inline without the slash command:

```
optimize: fix the login page it's broken sometimes and also the signup has issues
```

## Optimization Principles

- **Decompose** vague requests into specific, concrete actions
- **Structure** work into distinct subtasks with clear ordering
- **Eliminate ambiguity** by inferring success criteria and scope boundaries
- **Add diagnostic depth** with investigation questions and edge cases
- **Preserve intent** — never change what the user is asking for
