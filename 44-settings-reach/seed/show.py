"""Prints, from the mod's newest snapshot, what the mod read back and what the engine reports."""
import glob, json
f = sorted(glob.glob('/tmp/settings-reach-demo/*-turn.json'))[-1]
d = json.load(open(f))
see, use = d.get('modSees', {}), d.get('usage', {})
print('MOD read-back   outputStyle      =', see.get('outputStyle'))
print('MOD read-back   autoCompactWindow =', see.get('autoCompactWindow'))
rows = [r for r in d.get('configRows', []) if 'utput' in str(r.get('key', '')) + str(r.get('label', ''))]
print('ENGINE config   output style row  =', [(r.get('label'), r.get('value')) for r in rows])
print('ENGINE usage    rawMaxTokens      =', use.get('rawMaxTokens'), '(source:', str(use.get('autocompactSource')) + ', threshold:', str(use.get('autoCompactThreshold')) + ')')
