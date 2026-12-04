# ui.view

Not shown in a terminal recording: it needs a running agent to look at, and the person's own input (a press or a pick) behind the call. See [`20-subagents`](../../../20-subagents/README.md) for agents.

Puts an agent's transcript in the main view, as the person's own switch from the tasks list does; `{}` goes back to the main one. On the terminal the viewed agent takes the prompt's next Enter. In an app that switches views, only a Button's press moves its window.

Key code:

```tsx
onPress: () => $.ui.view({ agentId: agent.id })
onPress: () => $.ui.view({})   // back to the main conversation
```
