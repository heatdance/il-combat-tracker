# Sulphur & Sinew - Design Guidelines

This document outlines the visual identity and aesthetic guidelines for the Mork Borg Combat Tracker, based on the "Sulphur & Sinew" design system.

## 1. Vibe & Aesthetic
- **Core Inspirations:** 
    - **Mork Borg:** Brutalist, chaotic, high-contrast, yellow-on-black.
    - **Fear & Hunger:** Oppressive dark fantasy, grid-based character portraits, gritty textures.
    - **Marathon:** Clean, minimalist, high-contrast neon accents, utilitarian UI.
- **Color Palette:**
    - **Background:** Pitch-black (`#000000` or `#0a0a0a`).
    - **Text:** Stark off-white (`#e0e0e0`).
    - **Primary Accent (Mork Borg Yellow):** `#FFE500` or `#f5d41e`.
    - **Secondary Accents:** Neon Pink (`#FF007F`), Blood Red (`#FF0000`).
- **Typography:**
    - **Headings:** Heavy, brutalist sans-serif (e.g., Newsreader, italic, uppercase).
    - **Body:** Clean, highly legible sans-serif (e.g., Inter).
    - **UI/Numbers/Logs:** Utilitarian monospace or Space Grotesk.
- **Visual Elements:**
    - Stark borders (4px+).
    - Sharp 90-degree corners (no rounded edges).
    - High-contrast dividers.
    - Flat design (no soft shadows or gradients).
    - Grain/Noise textures (opacity ~0.05).

## 2. UI Components
- **Brutalist Shadows:** Use hard, offset shadows for primary containers (e.g., `box-shadow: 8px 8px 0 0 #f5d41e`).
- **Input Fields:** High-contrast borders, dark backgrounds, neon focus states.
- **Buttons:** Large, blocky, uppercase text, high-contrast hover states.
- **HP Bars:** Blocky, solid color fills (no gradients), stark borders.

## 3. UX Philosophy
- **Ultra-Minimalist:** Plain, stylish, and utilitarian.
- **Information Density:** High readability for critical stats (HP, dice rolls, turn order).
- **Flashy Accents:** Use neon colors sparingly but impactfully to draw the eye to critical actions or status changes.

## 4. Layout Constraints
- **Desktop-First:** Minimum width of 1024px or 1280px.
- **16:9 Aspect Ratio:** The main battle board should preserve a 16:9 ratio.
- **Fixed Side Panels:** Use fixed widths for logs and action panels to prevent layout crushing.
