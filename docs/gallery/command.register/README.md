# command.register

| Before: plain Claude Code | After: `/show command.register` |
|---|---|
| <img src="before.svg" width="400" alt="before"> | <img src="after.svg" width="400" alt="after"> |

![command.register animation](recording.svg)

Adds a new slash command to the menu while the session runs. The picture shows `/gallery` typed and the menu listing the new `gallery-hello` command.

Shown here: picture of the call. Recorded by `gallery/blocks` (the mod in this repository): a plain moment first, then `/show command.register` runs it.

Key code:

```tsx
await $.command.register({ name: 'gallery-hello', description: 'a command a mod added just now' })
```
