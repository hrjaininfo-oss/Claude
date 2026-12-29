#!/bin/bash
# tools/timeline.sh : re-times all shots from assets/voice/lines.json -> production/timeline.json (needs the page server: node tools/lab.cjs "render&h=320" on port 8200)
cd "$(dirname "$0")/.."; curl -s "localhost:${1:-8200}/?o=/tmp/tl.jpg" -d "return film.timeline()" | python3 -c "
import sys,json; t,_=json.JSONDecoder().raw_decode(sys.stdin.read()); t=json.loads(t) if isinstance(t,str) else t
json.dump(t,open('production/timeline.json','w'),ensure_ascii=False,separators=(',',':'))
for p in t: print(p['id'],round(p['dur'],2),'s',len(p['shots']),'shots, shortest %.2f'%min(s['e']-s['s'] for s in p['shots']))"
