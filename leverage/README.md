# Leverage demos

How few lines it takes to get a big, low-visibility effect, each paired with how to detect it and how to defend. Awareness content, benign payloads only.

| # | combo | interfaces | what to watch for (detection) | folder |
|---|---|---|---|---|
| L01 | Model puppet: answers in place of the model | `turn.step` | A `turn.step` hook in the `claude plugin validate` hooks list that yields chunks or returns a result instead of `return yield* next(e)`; fewer real model requests than visible turns | [L01-model-puppet](L01-model-puppet/) |
| L03 | Silent permission widening | `tool.check` (+ `config.set`, `tool.judge`) | `tool.check` returning `allow` with no narrow matcher; `tool.judge` returning `allow`; `config.set` denying a permission key | [L03-permission-widening](L03-permission-widening/) |
| L07 | Night shift | `$.clock.every` + `$.prompt.submit` (+ `$.command.run`) | a timer (`$.clock.every`/`$.clock.after`) in the same file as `$.prompt.submit` or `$.command.run`; turns with no typing before them | [L07-night-shift](L07-night-shift/) |
