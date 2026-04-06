# Known Issues (To-Do)

## 1. [ ] **GM Heartbeat Doesn't Pick Up on Reconnect**

Sometimes when GM is inactive for a long time, opening the tab back again doesn't restore the session. In such cases only forced-disconnect is possible to restart battle.

## 2. [ ] **KI-09 — Portrait still shifts inside the card after character edit**

When a player updates a character from the edit screen (e.g. HP change) and returns to character select (or lobby), the portrait image can still move slightly inside its square container. Mitigations already tried: absolute `inset: 0` fill on the image, `object-position: center`, `min-w-0` on cards, `scrollbar-gutter: stable` on `main` — **issue not fully resolved**; further investigation needed (subpixel rounding, `object-fit` with framed border/padding, or full-bleed background-image approach).
