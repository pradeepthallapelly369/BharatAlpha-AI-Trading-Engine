# Prompt Master Integration

## Identity & Trigger
- Prompt Master is an open-source engine (15,500+ stars) that structures rough, vague prompts into production-ready prompts with zero token waste.
- Trigger: Activates whenever asked to write, improve, fix, or optimize a prompt for any AI tool (Claude, Cursor, ChatGPT, Antigravity, Midjourney).

## Hard Rules
- Always confirm target tool before outputting.
- Extract: Task, Target Tool, Output Format, Constraints, Scope.
- Follow template library in .agents/skills/prompt-master/references/templates.md.
- Output: Single copyable block + Target tool name + 1-sentence optimization rationale + max 2-line setup note.
