# Modern Indie • Dark Mode Colour Palette

A warm, high-contrast dark mode colour scheme built around the fixed Duck Yellow (`#FFC61A`) logo colour, pairing it with Warm Coral and rich, blue-free charcoals.

## Colour Swatches

| Role | Name | Hex Code | Usage |
| :--- | :--- | :--- | :--- |
| **Primary / Brand** | Duck Yellow | `#FFC61A` | Duck logo, primary CTAs, key highlights |
| **Secondary Accent** | Warm Coral | `#FF6B4A` | Badges, hover states, interactive highlights |
| **Main Background** | Deep Ink Charcoal | `#14161A` | Page background |
| **Elevated Surface** | Elevated Charcoal | `#232731` | Cards, navigation bar, modals |
| **Primary Text** | Warm Cream | `#F5F2EB` | Headings, main body copy |
| **Muted Text / Borders** | Sandstone | `#9C9588` | Subtext, labels, subtle borders |

---

## Quick Usage & Accessibility Guidelines

* **Contrast on Yellow:** Never place white or Warm Cream text on `#FFC61A`. Always use **Deep Ink Charcoal (`#14161A`)** for text or icons on yellow buttons and banners.
* **Balance (60-30-10 Rule):**
  * **60%** — Deep Ink Charcoal (`#14161A`) for the main canvas.
  * **30%** — Elevated Charcoal (`#232731`) & Warm Cream (`#F5F2EB`) for structure and typography.
  * **10%** — Duck Yellow (`#FFC61A`) & Warm Coral (`#FF6B4A`) for focal points and actions.

---

## CSS Custom Properties

Drop these straight into your stylesheet to get started:

```css
:root {
  /* Brand & Accents */
  --color-duck-yellow: #FFC61A;
  --color-warm-coral: #FF6B4A;

  /* Backgrounds & Surfaces */
  --color-bg-main: #14161A;
  --color-bg-surface: #232731;

  /* Typography & Borders */
  --color-text-primary: #F5F2EB;
  --color-text-muted: #9C9588;
}
```