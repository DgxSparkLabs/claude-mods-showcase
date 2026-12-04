# Svg

Reference entry: [`Svg`](../../DOLLAR_REFERENCE.md#ref-svg)

Not shown in a terminal recording: it is desktop and mobile only, and a terminal cannot draw it.

A vector drawing, shown on the desktop and mobile apps (the terminal has no Svg). `alt` is required for a reader that cannot see it; `isInteractive` lets CSS hover and SMIL animation run.

Key code:

```tsx
<Svg alt="a pulsing dot" width={120} height={120} isInteractive
  source={'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">' +
    '<circle cx="50" cy="50" r="20" fill="magenta"><animate attributeName="r" values="20;35;20" dur="2s" repeatCount="indefinite"/></circle></svg>'} />
```
