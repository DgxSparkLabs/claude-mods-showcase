import re, sys, json
# Prints the mod log in plain words: the rewrite line, each helper progress report, the helper's final report.
txt = open(sys.argv[1]).read()
m = re.search(r'REWRITE\(G\) Agent call prompt: (\d+) chars -> (\d+) chars; added="\s*(After each.*?)"\s*$', txt, re.M | re.S)
if m: print(f'REWRITE  the mod added one order to the helper task ({m.group(1)} -> {m.group(2)} chars):\n         "{m.group(3).strip()}"\n')
for l in txt.splitlines():
    m = re.search(r'CALL helper:(\w+) tool=\S*report_progress args=(\{.*)', l)
    if m:
        try: t = json.loads(m.group(2))['text']
        except Exception: t = m.group(2)
        print(f'helper {m.group(1)[:4]}... reported: "{t}"')
    m = re.search(r'REPORT agent=(\w+) to=\S+ text=(".*")', l)
    if m: print(f'\nhelper {m.group(1)[:4]}... final report:\n  ' + re.sub(r'/tmp/\S*?/(r\d)/', './', json.loads(m.group(2))).replace('\n', ' ')[:300])
