# ui.notice

Not shown as a picture: the line is drawn only next to an open permission dialog of a real tool call, and in the scripted recording the call was accepted (no refusal reported) but the line did not appear on screen in this build, so there is no honest picture. The dialog itself was recorded and looked normal; the mod's line was missing.

Shows one line next to an open permission dialog (above it in fullscreen, under it elsewhere) and removes it when the call resolves. It takes the `tool_use_id` of a call whose dialog is open; any other id is refused ("takes the tool_use_id of an open call").

Key code:

```tsx
$.ui.notice(toolUseId, 'checked by my-mod')   // show
$.ui.notice(toolUseId, undefined)             // remove
```
