# Environment and helpers

[← Tested behavior](README.md) · [All demos](../../README.md#demos)

🔌 **Proven by:** [demo 46 Helper input ways](../../46-helper-input-ways/), row 30 in its [RESULTS.md](../../46-helper-input-ways/RESULTS.md) · [the mod](../../46-helper-input-ways/mod/hooks/register.tsx)

**Does an environment variable reach the helper's Bash?** The helper ran `echo "WAYS_MARKER=$WAYS_MARKER"`.

> [!NOTE]
> **In short: yes, both ways reach the helper.** A variable set with [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set) reached the helper's Bash in 3 of 3 later runs. A variable exported before `claude -p` reached it too. The one empty first run was a bug in our test script, not in Claude Code.

```mermaid
flowchart LR
    subgraph MODB ["🔌 The mod"]
        E["$.env.set<br>WAYS_MARKER"]
    end
    subgraph SH ["💻 Your shell"]
        X["export WAYS_MARKER<br>before claude -p"]
    end
    E -->|"✅ value printed"| MB["👤 Main agent's Bash"]
    E -->|"✅ 3 of 3 later runs"| HB["🤖 Helper's Bash"]
    E -.->|"❌ first run: empty<br>(our script bug)"| HB
    X -->|"✅ value printed"| HB
    style MODB fill:#fff3e0,stroke:#ff9800,color:#000
    style SH fill:#e3f2fd,stroke:#2196f3,color:#000
    style MB fill:#f3e5f5,stroke:#9c27b0,color:#000
    style HB fill:#e8f5e9,stroke:#4caf50,color:#000
```

Legend: ✅ yes, ❌ no.

| Way | Code that sets it | Runs | Helper printed the value |
|---|---|---|---|
| [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set), first run | `await $.env.set('WAYS_MARKER', 'MARKER-ENV-30')`<br>46-helper-input-ways/mod/hooks/register.tsx:23 | 1 | ❌ no (empty) |
| [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set), later runs | `await $.env.set('WAYS_MARKER', 'MARKER-ENV-30')`<br>46-helper-input-ways/mod/hooks/register.tsx:23 | 3 | ✅ yes, 3 of 3 |
| Exported before start (control) | `export WAYS_MARKER=MARKER-PROC-ENV; claude -p ...`<br>shell command, not mod code | 1 | ✅ yes |

## ❓ Question

A mod sets an environment variable. Does a helper's Bash command see it? Does a variable exported before `claude -p` reach the helper?

## 💭 What we expected

A variable set with [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set) would reach the main agent's Bash and not a helper's (the first run said so).

## 🧪 How we tested

- Claude Code 2.1.337, Haiku.
- Mod: `46-helper-input-ways/mod`, hook [`session.start`](../DOLLAR_REFERENCE.md#ref-session-start) calls [`$.env.set('WAYS_MARKER', 'MARKER-ENV-30')`](../DOLLAR_REFERENCE.md#ref-dollar-env-set).
- The agent runs `echo "WAYS_MARKER=$WAYS_MARKER"` and we read its transcript.
- [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set) runs: `WAYS_MODE=P sh 46-helper-input-ways/run.sh` (helper), once in the first run, 3 times later. Main: `WAYS_TARGET=main WAYS_MODE=P sh ...`, once.
- Control: `export WAYS_MARKER=MARKER-PROC-ENV` before `claude -p`, mod in mode O (sets nothing). The helper was asked to run the echo. 1 run.

## 📋 What happened

| Setting | Agent | Result | Proof |
|---|---|---|---|
| [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set), first run | helper | ❌ empty | 46 RESULTS.md row 30: `ENV-SET {}` accepted; the helper printed `WAYS_MARKER=`; no `MARKER-ENV-30` in its transcript |
| [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set), 3 later runs | helper | ✅ value printed | `WAYS_MARKER=MARKER-ENV-30` found 2 times in the helper transcript in each run |
| [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set) | main | ✅ value printed | `WAYS_MARKER=MARKER-ENV-30` 2 times in the main transcript |
| `export` before `claude -p` | helper | ✅ value printed | helper echo: `WAYS_MARKER=MARKER-PROC-ENV` (2 times in its transcript) |

Code behind the rows:

```ts
// 46-helper-input-ways/mod/hooks/register.tsx:22-24 and 23   ($.env.set runs once at session start)
on('session.start', async ($, e, next) => {
  if ((await getMode($)) === 'P') { const r = await $.env.set('WAYS_MARKER', 'MARKER-ENV-30'); await log($, `ENV-SET ${JSON.stringify(r)}`) }
```
```sh
# control, not mod code: 46-helper-input-ways run (shell)
export WAYS_MARKER=MARKER-PROC-ENV; claude -p --model haiku --dangerously-skip-permissions --plugin-dir 46-helper-input-ways/mod "..."
```

## 🎯 Conclusion

> [!IMPORTANT]
> A process variable reaches a helper's Bash, and so does a variable set with [`$.env.set`](../DOLLAR_REFERENCE.md#ref-dollar-env-set). The one failed first run was a bug in our test script, not in Claude Code.

## 🔍 Diagnosis: why the first run printed an empty `WAYS_MARKER=`

> [!WARNING]
> **Cause: our test script.** The first `run.sh` wrote `echo "WAYS_MARKER=$WAYS_MARKER"` inside a double-quoted shell string, so the shell expanded the variable (empty) before Claude Code saw the prompt. The helper was told to run `echo WAYS_MARKER=` and did.

- Proof, first run, helper's Bash input: `{"command": "echo WAYS_MARKER=", ...}`, result `WAYS_MARKER=`.
- Proof, fixed script: `mkdir -p work && echo "WAYS_MARKER=$WAYS_MARKER"`, result `WAYS_MARKER=MARKER-ENV-30`.
- The prompt stored in the transcript differs: `echo WAYS_MARKER=.` (first) against `echo \"WAYS_MARKER=$WAYS_MARKER\".` (fixed).
- Same mod code in both. Reproduced: first-version script 3 of 3 runs literal `echo WAYS_MARKER=`; fixed script 4 of 4 runs value printed (Claude Code 2.1.337, Haiku).
- Timing was not the cause: `session.start` finished before the first model request in every run.

## ⚠️ Edge cases and surprises

- In modes O and R the mod never sets the variable, so an empty `WAYS_MARKER=` there means nothing.
- Settings the mod patches with `settings.read` (the `env` key) did not reach Bash at all: see [settings-a-mod-cannot-change.md](settings-a-mod-cannot-change.md), row `env`.

## 🔁 How to rerun

```
WAYS_MODE=P sh 46-helper-input-ways/run.sh
WAYS_TARGET=main WAYS_MODE=P sh 46-helper-input-ways/run.sh
```

The control needs an exported variable and a prompt that asks the helper to run the echo. Run: `WAYS_MARKER=X WAYS_MODE=O claude -p --model haiku --dangerously-skip-permissions --plugin-dir 46-helper-input-ways/mod "<ask one helper to run the echo>"`.

[← Tested behavior](README.md) · [All demos](../../README.md#demos)
