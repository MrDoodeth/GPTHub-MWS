# UI Style Guide — MTS True Tech Arena

All UI work follows the True Tech Arena / MTS brand aesthetic (https://truetecharena.ru/).

## Color palette

| Role | Color | Usage |
|---|---|---|
| Background base | `#0D0D0F` | Page root, main surface |
| Background secondary | `#141417` | Panels, sidebars |
| Background tertiary | `#1E1E24` | Cards, inputs |
| Primary accent | `#FF0032` | Buttons, active states, avatars, focus rings, send button |
| Primary accent hover | `#CC0028` | Hover state of accent elements |
| Secondary accent | `#007CFF` | Links, secondary actions |
| Secondary accent hover | `#0066D4` | Hover state of secondary elements |

## Typography

- **Font**: Inter (Google Fonts), weights 400–900, feature settings enabled for readability
- **Headings**: `font-black` / `font-extrabold` + `tracking-tight`
- **Body**: White / gray scale on dark backgrounds

## Component rules

**Borders**
- Default: `border-white/[0.05]` – `border-white/[0.10]`
- Active / focus: accent color borders

**Inputs**
- Focus ring: `ring-accent/20` + `border-accent/50`

**Cards**
- Slightly lighter background than parent + `border border-white/[0.06]`

**Scrollbar**
- Width: 4 px; dark track; accent thumb on hover

**Hero / auth screens**
- Subtle grid overlay (`opacity-[0.03]`) + red radial glow background

## Tailwind config keys

```js
// tailwind.config.js
colors: {
  surface: {
    DEFAULT: '#0D0D0F',
    secondary: '#141417',
    tertiary: '#1E1E24',
  },
  accent: {
    DEFAULT: '#FF0032',
    hover: '#CC0028',
    blue: '#007CFF',
    'blue-hover': '#0066D4',
  },
}
```
