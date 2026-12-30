import json, sys, os

def tsfmt(t):
    if t is None:
        return "??:??"
    m, s = divmod(int(round(t)), 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h:d}:{m:02d}:{s:02d}"
    return f"{m:d}:{s:02d}"

def build(src_dir):
    segs = json.load(open(os.path.join(src_dir, "transcript.medium.segments.json")))
    meta = json.load(open(os.path.join(src_dir, "transcript.medium.meta.json")))
    out = os.path.join(src_dir, "transcript.with_time.txt")
    lines = [f"# language={meta.get('language')} segments={len(segs)} duration={tsfmt(meta.get('duration',0))}"]
    for s in segs:
        t = s.get("start", s.get("from"))
        txt = (s.get("text") or "").strip()
        lines.append(f"[{tsfmt(t)}] {txt}")
    open(out, "w").write("\n".join(lines) + "\n")
    print(out, len(lines), "lines")

for d in sys.argv[1:]:
    build(d)
