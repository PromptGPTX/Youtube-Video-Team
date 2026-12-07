# Fonts

Place the following font files here for use by the engine:

## Required Fonts

| Font | Style Usage | Download |
|------|-------------|----------|
| **Inter** (Regular, Medium, Bold) | Long-form captions, UI text, body text | [Google Fonts](https://fonts.google.com/specimen/Inter) |
| **Montserrat** (Regular, Medium, Bold, ExtraBold) | Short-form blocks, titles, overlays | [Google Fonts](https://fonts.google.com/specimen/Montserrat) |
| **Bebas Neue** (Regular) | Short-form karaoke captions, big numbers | [Google Fonts](https://fonts.google.com/specimen/Bebas+Neue) |
| **JetBrains Mono** (Regular, Medium, Bold) | Code/terminal styles, build-in-public, data viz | [Google Fonts](https://fonts.google.com/specimen/JetBrains+Mono) |

## Installation

```bash
# Download and place in this directory:
# Inter-Regular.ttf, Inter-Medium.ttf, Inter-Bold.ttf
# Montserrat-Regular.ttf, Montserrat-Medium.ttf, Montserrat-Bold.ttf, Montserrat-ExtraBold.ttf
# BebasNeue-Regular.ttf
# JetBrainsMono-Regular.ttf, JetBrainsMono-Medium.ttf, JetBrainsMono-Bold.ttf
```

## Font Mapping in Styles

Styles reference fonts by family name. The engine resolves to the appropriate weight file:

- `Inter Medium` → `Inter-Medium.ttf`
- `Montserrat Bold` → `Montserrat-Bold.ttf`
- `Bebas Neue` → `BebasNeue-Regular.ttf`
- `JetBrains Mono` → `JetBrainsMono-Regular.ttf`

## License

All fonts above are SIL Open Font License (OFL) — free for commercial use.