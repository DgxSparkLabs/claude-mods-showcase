"""Usage: show.py LOGDIR. Prints one line from the newest snapshot the meter wrote in LOGDIR.
The numbers come from the engine itself ($.session.usage and $.config.list), not from the patch."""
import glob, json, sys
d = json.load(open(sorted(glob.glob(sys.argv[1] + '/*-turn.json'))[-1]))
see, use = d.get('modSees', {}), d.get('usage', {})
rows = [r for r in d.get('configRows', []) if r.get('key') == 'outputStyle']
style = str(rows[0].get('value') if rows else '?').replace('default', 'Default')
src = {'experiment': 'Claude Code default', 'auto': 'Claude Code default'}.get(str(use.get('autocompactSource')), str(use.get('autocompactSource')))
print(f"  answer style: {style} | window: {use.get('rawMaxTokens'):,} (source: {src})")
if sys.argv[2:] == ['readback']:
    print(f"  what the mod read back: outputStyle={see.get('outputStyle')}, autoCompactWindow={see.get('autoCompactWindow'):,}")
