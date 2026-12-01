import csv, subprocess, os
from concurrent.futures import ThreadPoolExecutor

CLIPS = 'clips60'
OUT = 'clips60_versions'
os.makedirs(OUT, exist_ok=True)

win = {}
for r in csv.DictReader(open('windows.csv')):
    win[r['narration_id']] = (float(r['action_start_in_clip']), float(r['action_end_in_clip']))

def make(r):
    nid = r['narration_id']
    src = os.path.join(CLIPS, nid + '.mp4')
    if not os.path.exists(src):
        return (nid, 'SOURCE MISSING')
    a_start, a_end = win[nid]
    jobs = [
        ('muted', ['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-c:v', 'copy', '-af', 'volume=0', '-c:a', 'aac', os.path.join(OUT, nid + '_muted.mp4')]),
        ('blackout', ['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', f"drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:enable='between(t,{a_start:.2f},{a_end:.2f})'", '-c:a', 'copy', os.path.join(OUT, nid + '_blackout.mp4')]),
        ('shift3', ['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-c:v', 'copy', '-af', 'adelay=3000|3000', '-c:a', 'aac', os.path.join(OUT, nid + '_shift3.mp4')]),
        ('soundonly', ['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', 'drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill', '-c:a', 'copy', os.path.join(OUT, nid + '_soundonly.mp4')]),
    ]
    done = []
    for name, cmd in jobs:
        out = cmd[-1]
        if os.path.exists(out):
            done.append(name + ':there')
            continue
        p = subprocess.run(cmd, capture_output=True, text=True)
        done.append(name + ('' if p.returncode == 0 else ':FAILED'))
    return (nid, ' '.join(done))

rows = list(csv.DictReader(open('pick60.csv')))
with ThreadPoolExecutor(max_workers=6) as ex:
    for nid, msg in ex.map(make, rows):
        print(nid, msg, flush=True)
print('versions folder holds:', len(os.listdir(OUT)), 'files')
