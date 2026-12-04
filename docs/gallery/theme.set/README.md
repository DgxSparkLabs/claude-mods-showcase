# theme.set

Not shown in a terminal recording: the theme is drawn by the desktop and mobile apps, and the terminal ignores it.

Sets the session's one theme: a backdrop scene or still ground behind the conversation, a colour palette, light or dark override, sounds, and styles for the conversation rows. What a call leaves out is gone. The desktop and mobile apps draw it.

Key code:

```tsx
await $.theme.set({
  backdrop: { scene: 'lagoon', glass: { blur: 14, opacity: 0.55 } },
  overrideColorScheme: 'dark',
})
```
