# Content Production Engine — Plugin Layout

This is the Claude-plugin manifest root.

```
.claude-plugin/
  plugin.json        <- plugin manifest (name, version, commands, agents, skills)
  README.md          <- this file
```

The plugin loads:

- `../agents/`       — 12+ specialist agent definitions (markdown, frontmatter format)
- `../skills/`       — the skill packages (scriptwriter, editor, voice-cloner, ...)
- `../styles/`       — 200+ style recipes (short/ and long/)
- `../engine/`       — the local Python render engine (run.py + modules)
- `../assets/`       — fonts, kit templates, overlays, LUTs
