from __future__ import annotations
import json, time
from pathlib import Path
import joblib
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, f1_score, precision_score, recall_score
from sklearn.pipeline import Pipeline

ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'dataset/processed/primary_resume_posting_pairs.jsonl'
OUT=ROOT/'models/baseline'; OUT.mkdir(parents=True,exist_ok=True)
REPORT=ROOT/'reports/baseline'; REPORT.mkdir(parents=True,exist_ok=True)

rows=pd.read_json(DATA, lines=True).to_dict(orient='records')
def text(r): return f"{r.get('resume_text_norm','')} [JOB] {r.get('job_text_norm','')}"
sets={s:[r for r in rows if r['split']==s] for s in ('train','validation','development')}
pipe=Pipeline([
 ('tfidf',TfidfVectorizer(lowercase=False,ngram_range=(1,2),min_df=2,max_features=50000,sublinear_tf=True)),
 ('clf',LogisticRegression(max_iter=300,C=2.0,class_weight=None,random_state=42))
])
started=time.time(); pipe.fit([text(r) for r in sets['train']], [r['label'] for r in sets['train']])
artifact=OUT/'primary_tfidf_logreg_baseline.joblib'; joblib.dump(pipe,artifact,compress=3)
metrics={'model':'TF-IDF (1-2 gram, train-fitted) + multinomial LogisticRegression','target':'primary label only: high/medium/low','training_rows':len(sets['train']),'validation_rows':len(sets['validation']),'development_rows':len(sets['development']),'classes':list(pipe.named_steps['clf'].classes_),'fit_seconds':round(time.time()-started,3),'evaluations':{}}
for split in ('validation','development'):
 y=[r['label'] for r in sets[split]]; pred=pipe.predict([text(r) for r in sets[split]])
 metrics['evaluations'][split]={'accuracy':accuracy_score(y,pred),'precision_macro':precision_score(y,pred,average='macro',zero_division=0),'recall_macro':recall_score(y,pred,average='macro',zero_division=0),'f1_macro':f1_score(y,pred,average='macro',zero_division=0),'classification_report':classification_report(y,pred,labels=list(pipe.named_steps['clf'].classes_),output_dict=True,zero_division=0)}
(REPORT/'metrics.json').write_text(json.dumps(metrics,indent=2),encoding='utf-8')
lines=['# Primary-only baseline report','',f"Model: **{metrics['model']}**",'',f"- Training rows: {metrics['training_rows']:,}",f"- Classes: `{', '.join(metrics['classes'])}`",'- Auxiliary labels and data: not used.','- Held-out 747-row set: not read or evaluated.','- Vectorizer and classifier were fitted on the primary training split only.','', '## Metrics','', '| Split | Accuracy | Macro precision | Macro recall | Macro F1 |','|---|---:|---:|---:|---:|']
for s,m in metrics['evaluations'].items(): lines.append(f"| {s} | {m['accuracy']:.4f} | {m['precision_macro']:.4f} | {m['recall_macro']:.4f} | {m['f1_macro']:.4f} |")
lines += ['', '## Reproduction', '', 'Run `python scripts/train_baseline.py` from the project root. The model artifact is written under `models/baseline/`; metrics are written under `reports/baseline/metrics.json`.']
(REPORT/'BASELINE_REPORT.md').write_text('\n'.join(lines),encoding='utf-8')
print(json.dumps(metrics,indent=2))
