# InfoNotice

Reference entry: [`InfoNotice`](../../DOLLAR_REFERENCE.md#ref-infonotice)

InfoNotice is one dim status line under the logo (the model source, an experiment enrollment, a settings hint), with a trailing `/command`. A hook can rewrite its text or its command. Not shown in a terminal recording: it appears only when Claude Code has such a notice to print, and the recording setup (a plain Haiku session in a fresh folder) has none; a line such as the tmux focus-events hint is not this site, and the mod did not change it. Nothing is faked here.

```tsx
on('ui.render', { component: 'InfoNotice' }, async ($, e, next) => {
  return next({ ...e, props: { ...e.props, text: 'a mod rewrote this notice line', command: null } })
})
```
