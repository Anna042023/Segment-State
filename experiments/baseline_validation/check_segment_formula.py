import json, math
P=100
obs={}
for p in range(P):
    obs[p]=[(t, (((p*17+t*13)%101)-50)/11.0) for t in range(0,101,10)]

def direct(p):
    total=0.0
    rows=obs[p]
    for b in range(7,93):
        v=None
        for t,x in rows:
            if t<=b: v=x
            else: break
        if v is not None: total += v
    return total

def segment(p):
    total=0.0
    rows=obs[p]
    overlaps=0
    for i,(t,v) in enumerate(rows):
        e = rows[i+1][0] if i+1<len(rows) else 101
        lo=max(t,7); hi=min(e,93)
        if hi>lo:
            overlaps += 1
            total += (hi-lo)*v
    return total, overlaps

errs=[]; overlap=0
for p in range(P):
    d=direct(p); s,n=segment(p); overlap += n; errs.append(abs(d-s))
summary={
  'partitions':P,
  'observations':sum(len(v) for v in obs.values()),
  'generated_bucket_rows':P*(93-7),
  'overlapping_segments':overlap,
  'boundary_reconstructions':2*P,
  'max_abs_difference':max(errs),
  'all_equal_1e-12':all(e<=1e-12 for e in errs),
  'timing_claimed':False
}
print(json.dumps(summary,indent=2))
