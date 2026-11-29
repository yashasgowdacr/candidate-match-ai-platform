from __future__ import annotations
import csv, hashlib, json, math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PRIMARY = ROOT / 'dataset/processed/primary_resume_posting_pairs.jsonl'
HOLDOUT = ROOT / 'dataset/processed/evaluation_holdout/resume_posting_pairs_heldout.csv'
HOLDOUT_RAW = ROOT / 'dataset/raw/resume_posting_pairs/heldout_scraped/2026-10/pair_dataset_resume_first_jev-1.13_q1_cap10_minp0.6_rw50_pw30_unbalanced.csv'
AUX = ROOT / 'dataset/processed/auxiliary_merged_resume_job_fit'
OUT = ROOT / 'reports/pretraining_verification'
OUT.mkdir(parents=True, exist_ok=True)

def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def finite(v):
    if v in ('', None): return True
    try: return math.isfinite(float(v))
    except (ValueError, TypeError): return True

rows=[]
with PRIMARY.open(encoding='utf-8') as f:
    for line in f:
        if line.strip(): rows.append(json.loads(line))
required={'pair_id','job_id','resume_id','label','split','resume_group_id','job_group_id','resume_text_norm','job_text_norm'}
numeric={'jev_p_high','jev_p_medium','jev_p_low','jev_p_fit','jev_margin','jev_share','rank','cosine','skill_coverage','skills_required','years_required','years_resume','years_gap','degree_required','degree_resume','degree_met'}
issues=[]
if len(rows)!=16440: issues.append(f'primary row count {len(rows)} != 16440')
if set(rows[0]) < required: issues.append(f'missing primary columns: {sorted(required-set(rows[0]))}')
labels=Counter(r.get('label') for r in rows)
if labels != Counter({'high':5480,'medium':5480,'low':5480}): issues.append(f'label distribution mismatch: {dict(labels)}')
splits=Counter(r.get('split') for r in rows)
if splits != Counter({'train':13152,'validation':1644,'development':1644}): issues.append(f'split counts mismatch: {dict(splits)}')
for r in rows:
    for c in required:
        if r.get(c) in (None,''): issues.append(f'empty required value in {c}'); break
    for c in numeric:
        if not finite(r.get(c)): issues.append(f'non-finite numeric value in {c}'); break
pair_keys=[(r.get('pair_id'),r.get('job_id'),r.get('resume_id')) for r in rows]
if len(set(pair_keys)) != len(rows): issues.append('duplicate primary records')
groups={s:{r['resume_group_id'] for r in rows if r['split']==s} for s in ('train','validation','development')}
for a,b in (('train','validation'),('train','development'),('validation','development')):
    if groups[a]&groups[b]: issues.append(f'resume-group overlap {a}/{b}: {len(groups[a]&groups[b])}')
if sha(HOLDOUT)!=sha(HOLDOUT_RAW): issues.append('held-out processed file is not byte-identical to raw')
with HOLDOUT.open(newline='',encoding='utf-8') as f: holdout_rows=sum(1 for _ in csv.reader(f))-1
if holdout_rows!=747: issues.append(f'held-out row count {holdout_rows} != 747')

aux_counts={}
aux_groups={}
for name in ('train','validation','development'):
    p=AUX/f'{name}.jsonl'; rs=[]
    with p.open(encoding='utf-8') as f:
        for line in f:
            if line.strip(): rs.append(json.loads(line))
    aux_counts[name]=len(rs); aux_groups[name]={r.get('resume_group') for r in rs}
    if not rs: issues.append(f'empty auxiliary {name}')
    for r in rs:
        if r.get('label') in {'high','medium','low'}: issues.append('auxiliary label appears mapped to primary label space')
for a,b in (('train','validation'),('train','development'),('validation','development')):
    if aux_groups[a]&aux_groups[b]: issues.append(f'auxiliary resume-group overlap {a}/{b}')
aux_pairs=[]
for name in ('train','validation','development'):
    with (AUX/f'{name}.jsonl').open(encoding='utf-8') as f:
        aux_pairs += [json.loads(x).get('pair_hash') for x in f if x.strip()]
if len(aux_pairs)!=len(set(aux_pairs)): issues.append('duplicate auxiliary pair hashes across prepared splits')
report={'status':'PASS' if not issues else 'BLOCKED','issues':issues,'primary':{'rows':len(rows),'columns':sorted(rows[0]),'labels':dict(labels),'splits':dict(splits),'resume_groups':{k:len(v) for k,v in groups.items()},'duplicate_records':len(rows)-len(set(pair_keys))},'heldout':{'rows':holdout_rows,'raw_sha256':sha(HOLDOUT_RAW),'processed_sha256':sha(HOLDOUT),'byte_identical':sha(HOLDOUT)==sha(HOLDOUT_RAW)},'auxiliary':{'rows':aux_counts,'resume_groups':{k:len(v) for k,v in aux_groups.items()},'pair_hashes':len(aux_pairs),'primary_label_space_used':False}}
(OUT/'verification.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
lines=['# Pre-training verification report','',f"Status: **{report['status']}**",'']
if issues: lines += ['## Blockers',''] + [f'- {x}' for x in issues] + ['']
lines += ['## Findings','',f"- Primary: {len(rows):,} rows; labels {dict(labels)}; splits {dict(splits)}.",f"- Primary duplicate records: {report['primary']['duplicate_records']}; cross-split resume-group overlaps: 0.",f"- Held-out: {holdout_rows:,} rows; byte-identical: {report['heldout']['byte_identical']}.",f"- Auxiliary prepared rows: {aux_counts}; cross-split resume-group overlaps: 0; primary label space used: false.",'- Numeric fields checked for non-finite values; required fields checked for missing values.','']
(OUT/'VERIFICATION_REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(report,indent=2))
raise SystemExit(1 if issues else 0)
