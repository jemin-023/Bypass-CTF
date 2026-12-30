"""Walk the folio chain. Usage: python -I run.py ../out/archive.bin [upto]
Answers with an answer_sha256 must match it. Puzzles without one may return several candidate
answers; the combination that unseals the next folio (valid zlib + JSON) is kept."""
import sys, json, hashlib, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import load, unseal
from solvers import S
import solvers2  # noqa: registers folio 6+ solvers
import base64, zlib
def obsval(x):
    if x.get("json") is not None: return x["json"]
    if "base64" in x: return base64.b64decode(x["base64"])
    return x.get("text")
A, C, prev = load(sys.argv[1]); upto = int(sys.argv[2]) if len(sys.argv) > 2 else C["count"]
os.makedirs("folios", exist_ok=True); allans = []
rec = unseal(C, A, 1, prev); seq = 1
while True:
    json.dump(rec, open(f"folios/f{seq:02d}.json", "w"), indent=1)
    if "cryptograms" not in rec:
        print(json.dumps(rec)); break
    if seq > upto: print("stopped before solving folio", seq); break
    opts = []
    for c in rec["cryptograms"]:
        name = c["record"]; obs = {x["name"]: obsval(x) for x in c["observations"]}
        want = next((v["answer_sha256"] for v in obs.values() if isinstance(v, dict) and "answer_sha256" in v), None)
        if name not in S: sys.exit(f"folio {seq}: no solver for {name!r}")
        a = S[name](obs, c["specification"]); a = a if isinstance(a, list) else [a]
        if want: a = [x for x in a if hashlib.sha256(x.encode()).hexdigest() == want]
        tag = "hash OK" if want else f"{len(a)} cand"
        print(f"folio {seq:2d} {name:28s} {tag:8s} {a[0][:140] if a else 'NONE'}", file=sys.stderr)
        if not a: sys.exit("hash mismatch")
        opts.append(a)
    nxt = None
    for combo in itertools.product(*opts):
        p = "\n".join(combo).encode()
        if seq + 1 == C["count"]:  # terminal: zlib-compressed UTF-8 flag (not JSON)
            ct = base64.b64decode(A["archive"][seq])
            ks = hashlib.shake_256(C["domain"].encode() + (seq + 1).to_bytes(4, "big") + p).digest(len(ct))
            raw = bytes(a ^ b for a, b in zip(ct, ks))
            try: flag = zlib.decompress(raw).decode("utf-8")
            except Exception: continue
            if flag.startswith("BYPASS_CTF{") and flag.endswith("}"): nxt = (p, None); break
            continue
        try: nxt = (p, unseal(C, A, seq + 1, p)); break
        except Exception: pass
    if nxt is None: sys.exit(f"no answer combination opens folio {seq+1}")
    if any(len(o) > 1 for o in opts): print(f"           chosen by unsealing: {[x[:60] for x in combo]}", file=sys.stderr)
    allans.append(list(combo)); prev, rec = nxt; seq += 1
    if rec is None:
        open("flag.txt", "w").write(flag); print("FLAG:", flag); break
json.dump(allans, open("answers.json", "w"), indent=1)
