import csv, subprocess, os
from concurrent.futures import ThreadPoolExecutor

ROOTS = {'55': 'https://data.bris.ac.uk/datasets/3h91syskeag572hl6tvuovwv4d',
         '100': 'https://data.bris.ac.uk/datasets/2g1n6qdydwa9u22shpxqzp0t8m'}
MAP = 'epic-kitchens-download-scripts/data/md5.csv'
OUT = 'clips60'
os.makedirs(OUT, exist_ok=True)

addr = {}
for row in csv.reader(open(MAP)):
    if len(row) < 3:
        continue
    path, ds = row[1], row[2]
    name = os.path.basename(path)
    if name.endswith('.MP4'):
        addr[name[:-4]] = ROOTS.get(ds, ROOTS['100']) + '/' + path

def t(s):
    h, m, sec = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(sec)

def cut(r):
    vid, nid = r['video_id'], r['narration_id']
    out = os.path.join(OUT, nid + '.mp4')
    if os.path.exists(out):
        return (nid, 'already there')
    if vid not in addr:
        return (nid, 'NO ADDRESS FOUND')
    start = max(0.0, t(r['start_timestamp']) - 5)
    dur = (t(r['stop_timestamp']) - t(r['start_timestamp'])) + 9
    cmd = ['ffmpeg', '-loglevel', 'error', '-ss', f'{start:.2f}', '-i', addr[vid],
           '-t', f'{dur:.2f}', '-c:v', 'libx264', '-c:a', 'aac', out]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return (nid, 'cut' if p.returncode == 0 else 'FAILED')

rows = list(csv.DictReader(open('pick60.csv')))
with ThreadPoolExecutor(max_workers=6) as ex:
    for nid, msg in ex.map(cut, rows):
        print(nid, msg, flush=True)
print('folder holds:', len(os.listdir(OUT)), 'files')
