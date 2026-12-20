#!/usr/bin/env python3
"""動画を一覧に足す： ./足す.py <YouTubeのURL> ["短い題"] ["作った人"]
同じ動画がもうあれば、概要欄と長さだけ新しくする。限定公開・埋め込み不可の動画は足さない。"""
import json, subprocess, sys, pathlib
P = pathlib.Path(__file__).with_name('videos.json')
url, title, by = (sys.argv[1:] + [None, None])[:3]
raw = subprocess.run(['yt-dlp', '--no-playlist', '--skip-download', '--socket-timeout', '15', '--print',
    '%(.{id,title,channel,duration,description,availability,playable_in_embed})j', url],
    check=True, capture_output=True, text=True).stdout
d = json.loads(raw)
if d.get('availability') != 'public': sys.exit('公開の動画ではないので足しません（ページは誰でも見られるため）')
if not d.get('playable_in_embed'): sys.exit('この動画は、YouTubeの外では再生できない設定です')
m, s = divmod(int(d['duration']), 60); h, m = divmod(m, 60)
length = f'{h}時間{m}分' if h else f'{m}分{s}秒' if m < 20 else f'{m}分'
vs = json.loads(P.read_text())
v = next((x for x in vs if x['id'] == d['id']), None)
if v is None: v = {'id': d['id'], 'title': d['title'], 'by': d['channel']}; vs.append(v)
if title: v['title'] = title
if by: v['by'] = by
v['len'] = length; v['desc'] = (d.get('description') or '').strip()
P.write_text(json.dumps(vs, ensure_ascii=False, indent=1) + '\n')
print(v['title'], '/', v['by'], '/', length)
