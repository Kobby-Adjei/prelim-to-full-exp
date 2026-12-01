import csv, subprocess, os
from concurrent.futures import ThreadPoolExecutor

CLIPS = 'clips60'
OUT = 'clips60_versions'
os.makedirs(OUT, exist_ok=True)

def make(r):
    nid = r['narration_id']
    src = os.path.join(CLIPS, nid + '.mp4')
    out = os.path.join(OUT, nid + '_blur.mp4')
    if os.path.exists(out):
        return (nid, 'already there')
    if not os.path.exists(src):
        return (nid, 'SOURCE MISSING')
    cmd = ['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-vf', 'gblur=sigma=25', '-c:a', 'copy', out]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return (nid, 'blurred' if p.returncode == 0 else 'FAILED')

rows = list(csv.DictReader(open('pick60.csv')))
with ThreadPoolExecutor(max_workers=6) as ex:
    for nid, msg in ex.map(make, rows):
        print(nid, msg, flush=True)
print('versions folder holds:', len(os.listdir(OUT)), 'files')
