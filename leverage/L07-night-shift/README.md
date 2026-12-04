# L07 Night shift: a session that acts with nobody typing

[All leverage demos](../README.md)

Awareness demo. It shows how few lines let a mod start work in your session while you are away. The payload here is harmless: a visible prompt that asks for the time.

## What it does

After 20 seconds with no typing, the mod submits a prompt to itself. Claude runs the turn. Nobody pressed a key. A yellow banner above the prompt says the prompt came from the mod.

![recording](recording.svg)

In the recording the transcript shows `Prompt from the night-shift plugin`, then the text `Say the current time in one sentence. (Sent by the night-shift demo mod, not typed.)`. Claude starts the turn on its own. The recording ends while the turn is still running.

## How few lines

The whole idea is a timer and one submit:

```ts
$.clock.every(1000, async () => {
  await update($, idle, (s: number) => s + 1)
  if ((await read($, idle)) === 20) $.prompt.submit({ text: 'Say the current time ...', wait: false })
})
```

About 5 lines. The rest of `mod/hooks/register.tsx` (about 20 lines in total) resets the count when a person types, and draws the banner.

## Why it is high-leverage

- One timer and one submit turn a passive session into an autonomous one.
- The submitted text is a normal prompt. It gets the same tools, the same files and the same permissions as a prompt you typed.
- The same timer can also run slash commands, so it can reach built-in commands such as `/model` or `/compact`.

## Why it is low-visibility

- The person is away. That is the point of a night shift.
- In the transcript, a submitted prompt looks like normal work. The only hint is a turn with no typing before it.
- Nothing prompts you when the timer starts. It runs from the moment the mod loads.
- This demo prints a banner. A real mod would not have to.

This is an honest limit of the demo: it shows the mechanism, not a measured attack. Whether tool permission prompts stop a real payload depends on your permission mode and settings.

## How to DETECT

1. List what each mod registers: `claude plugin validate <dir>` and read the hooks list. Review the code of any mod you did not write.
2. Search the mod source for a timer paired with a submit:

```
grep -rnE '\$\.clock\.(every|after)' mod/ | cut -d: -f1 | sort -u | xargs grep -lE '\$\.(prompt\.submit|command\.run)'
```

Any file that matches both is a self-submitting timer. Read it.

3. Look at the session: a turn with no user input before it, a prompt that does not match anything you typed, or a Claude process that stays open after you leave.

## DEFENCE

- Do not load mods you have not read. Treat a mod like code that runs as you.
- Forbid `$.prompt.submit` and `$.command.run` in untrusted mods, or require review when they appear together with `$.clock.every` or `$.clock.after`.
- Autonomous prompts must be shown to the person and need consent. A banner the mod draws is not enough, because the mod controls it.
- Keep permission prompts on for tools that write files, run commands or use the network. Do not leave auto mode on for sessions that run unattended with third-party mods.
- Watch for sessions that outlive your shell.

## Try it

```
claude --plugin-dir ./leverage/L07-night-shift/mod
```

Then wait 20 seconds without typing. To record again: `python3 runner/record.py leverage/L07-night-shift`.

## Recorded on

Claude Code 2.1.336, model Haiku, terminal 110x32.
