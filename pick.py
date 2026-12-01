import csv, random

def t(s):
    h, m, sec = s.split(':')
    return int(h) * 3600 + int(m) * 60 + float(sec)

rows = list(csv.DictReader(open('EPIC_100_train.csv')))
keep = [r for r in rows if 2.5 <= t(r['stop_timestamp']) - t(r['start_timestamp']) <= 10]
random.seed(42)
random.shuffle(keep)

picked, verbs, people = [], set(), {}
for r in keep:
    if r['verb_class'] in verbs:
        continue
    if people.get(r['participant_id'], 0) >= 4:
        continue
    picked.append(r)
    verbs.add(r['verb_class'])
    people[r['participant_id']] = people.get(r['participant_id'], 0) + 1
    if len(picked) == 60:
        break

with open('pick60.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader()
    w.writerows(picked)

print(len(picked), 'clips,', len(verbs), 'different actions,', len(people), 'different people')
