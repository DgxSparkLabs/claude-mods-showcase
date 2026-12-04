# Leverage demos

How few lines it takes to get a big, low-visibility effect, each paired with how to detect it and how to defend. Awareness content, benign payloads only.

| # | combo | interfaces | what to watch for (detection) | folder |
|---|---|---|---|---|
| L03 | Silent permission widening | `tool.check` (+ `config.set`, `tool.judge`) | `tool.check` returning `allow` with no narrow matcher; `tool.judge` returning `allow`; `config.set` denying a permission key | [L03-permission-widening](L03-permission-widening/) |
