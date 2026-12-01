import csv, subprocess, os, zlib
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

def lead_for(nid):
    return 3.0 + (zlib.crc32(nid.encode()) % 501) / 100.0

def cut(r):
    vid, nid = r['video_id'], r['narration_id']
    out = os.path.join(OUT, nid + '.mp4')
    start_ts, stop_ts = t(r['start_timestamp']), t(r['stop_timestamp'])
    lead = min(lead_for(nid), start_ts)
    cut_start = start_ts - lead
    dur = lead + (stop_ts - start_ts) + 4
    win = {'narration_id': nid, 'video_id': vid,
           'lead_in_sec': f'{lead:.2f}', 'action_start_in_clip': f'{lead:.2f}',
           'action_end_in_clip': f'{lead + (stop_ts - start_ts):.2f}',
           'clip_duration_sec': f'{dur:.2f}'}
    if os.path.exists(out):
        return (nid, 'already there', win)
    if vid not in addr:
        return (nid, 'NO ADDRESS FOUND', win)
    cmd = ['ffmpeg', '-loglevel', 'error', '-ss', f'{cut_start:.2f}', '-i', addr[vid],
           '-t', f'{dur:.2f}', '-c:v', 'libx264', '-c:a', 'aac', out]
    p = subprocess.run(cmd, capture_output=True, text=True)
    return (nid, 'cut' if p.returncode == 0 else 'FAILED', win)

rows = list(csv.DictReader(open('pick60.csv')))
windows = []
with ThreadPoolExecutor(max_workers=6) as ex:
    for nid, msg, win in ex.map(cut, rows):
        print(nid, msg, flush=True)
        windows.append(win)
with open('windows.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=['narration_id', 'video_id', 'lead_in_sec',
                                      'action_start_in_clip', 'action_end_in_clip', 'clip_duration_sec'])
    w.writeheader()
    w.writerows(windows)
print('folder holds:', len(os.listdir(OUT)), 'files')
