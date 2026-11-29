# Pre-training verification report

Status: **PASS**

## Findings

- Primary: 16,440 rows; labels {'high': 5480, 'medium': 5480, 'low': 5480}; splits {'train': 13152, 'validation': 1644, 'development': 1644}.
- Primary duplicate records: 0; cross-split resume-group overlaps: 0.
- Held-out: 747 rows; byte-identical: True.
- Auxiliary prepared rows: {'train': 65923, 'validation': 7669, 'development': 6425}; cross-split resume-group overlaps: 0; primary label space used: false.
- Numeric fields checked for non-finite values; required fields checked for missing values.
