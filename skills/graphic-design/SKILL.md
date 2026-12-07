---
name: graphic-design
description: Design overlays, lower thirds, captions boxes, and thumbnails from a style recipe — palette, fonts, safe zones.
---

# Graphic Design Skill

## Inputs
- `styles/<format>/<style>.json` → `palette`, `fonts`, `overlay` blocks.
- Fonts live in `assets/fonts/` (Inter, Montserrat, Bebas Neue, JetBrains Mono).

## Rules
1. **Safe zones**
   - 9:16 (1080x1920): keep text 64px from edges; caption band between
     y=1300 and y=1650 (above TikTok/Shorts UI).
   - 16:9 (1920x1080): 96px margins; lower-third band y=760..980.
2. **Palette discipline** — background from neutrals, ONE accent for
   highlights/progress, text near-white/near-black. Max 3 visible colors.
3. **Typography**
   - Captions: Inter Bold / Montserrat ExtraBold, uppercase for shorts.
   - Titles/numbers: Bebas Neue.
   - Code/tech: JetBrains Mono.
   - Min size 44px (shorts) / 36px (long) at export resolution.
4. **Overlays** — export PNG with alpha at 2x, name
   `overlay_<style>_<slot>.png` where slot ∈ {lower-third, progress, card,
   badge, caption-box, glow}.

## Thumbnail spec
- 1280x720 (long) / 1080x1920 cover frame (shorts).
- Focal subject occupies >= 40%; overlay text <= 5 words, >= 120px cap height.
- One accent glow behind subject; vignette 15%.
