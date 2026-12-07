# Tested behavior

[← Repository README](../../README.md) · [All demos](../../README.md#demos)

This folder records what we tested in Claude Code mods, how we tested it, and what we found. Read it so you are not surprised later.

> [!TIP]
> **Start here.** Want to know how to reach a helper agent? Read [giving-information-to-agents.md](giving-information-to-agents.md). Not sure a setting works from a mod? Read [settings-a-mod-cannot-change.md](settings-a-mod-cannot-change.md). Does an environment variable reach a helper? Read [environment-and-helpers.md](environment-and-helpers.md).

```mermaid
flowchart LR
    Q{{"What do you want to know?"}}
    Q --> A["🧭 Which channel reaches<br>a helper or the main agent?"]
    Q --> B["⚙️ Which settings can<br>a mod patch?"]
    Q --> C["🌱 Does an environment<br>variable reach a helper?"]
    A --> PA["📄 giving-information-to-agents"]
    B --> PB["📄 settings-a-mod-cannot-change"]
    C --> PC["📄 environment-and-helpers"]
    PA --> D45["🔌 demos 45 and 46"]
    PB --> D44["🔌 demo 44"]
    PC --> D46["🔌 demo 46"]
    style Q fill:#fff3cd,stroke:#ff9800,color:#000
    style A fill:#e3f2fd,stroke:#2196f3,color:#000
    style B fill:#f3e5f5,stroke:#9c27b0,color:#000
    style C fill:#e8f5e9,stroke:#4caf50,color:#000
    style PA fill:#e3f2fd,stroke:#2196f3,color:#000
    style PB fill:#f3e5f5,stroke:#9c27b0,color:#000
    style PC fill:#e8f5e9,stroke:#4caf50,color:#000
    style D45 fill:#fff3e0,stroke:#ff9800,color:#000
    style D44 fill:#fff3e0,stroke:#ff9800,color:#000
    style D46 fill:#fff3e0,stroke:#ff9800,color:#000
```

Every page has the same layout:

1. ❓ Question
2. 💭 What we expected
3. 🧪 How we tested (exact command, model, version, runs)
4. 📋 What happened (verbatim proof lines)
5. 🎯 Conclusion
6. ⚠️ Edge cases and surprises
7. 🔁 How to rerun

Every result shows the exact code the mod executed, with file:line.

Rules for every claim:

- A claim cites its proof: a line in a RESULTS.md file or a log line.
- If we only read it in the Claude Code type file, the page says "documented only (types line N), not run".
- Type-file line numbers are from version 2.1.333. Runs are on 2.1.337. Lines inside types can be off by about 15.

## Pages

Legend: ✅ works, ❌ no effect, ⚠️ partly, ➖ not observed. 🔌 = the demo that proves the page.

| Page | Answers | 🔌 Proven by |
|---|---|---|
| 🧭 [giving-information-to-agents.md](giving-information-to-agents.md) | How do I give a helper (sub-agent) or the main agent extra information? Which way should I use? What surprised us? | [demo 45](../../45-subagent-hint/) ([RESULTS.md](../../45-subagent-hint/RESULTS.md)), [demo 46](../../46-helper-input-ways/) ([RESULTS.md](../../46-helper-input-ways/RESULTS.md)) |
| ⚙️ [settings-a-mod-cannot-change.md](settings-a-mod-cannot-change.md) | Which settings can a mod patch with `settings.read`, and which have no effect? | [demo 44](../../44-settings-reach/) ([RESULTS.md](../../44-settings-reach/RESULTS.md)) |
| 🌱 [environment-and-helpers.md](environment-and-helpers.md) | Does an environment variable reach a helper's Bash? ([`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set)) | [demo 46](../../46-helper-input-ways/) (row 30 in [RESULTS.md](../../46-helper-input-ways/RESULTS.md)) |

## Words used

- 👤 **Main agent**: the agent the person talks to.
- 🤖 **Helper**: an agent the main agent starts with the Agent tool. Also called a sub-agent.
- 🔌 **Mod**: a plugin whose hooks run inside the Claude Code process.
- 🏷️ **Marker**: a unique word a hook adds, so we can search for it in a transcript.

[← Repository README](../../README.md) · [All demos](../../README.md#demos)
