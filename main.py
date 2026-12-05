#!/usr/bin/env python3
"""Local tabletop scorebook: add players, record rounds, view standings, export CSV."""
import argparse,csv,json,sys
from pathlib import Path
def read(p):
 if not p.exists(): return {"players":[],"rounds":[]}
 d=json.loads(p.read_text(encoding="utf-8"))
 if not isinstance(d,dict) or not isinstance(d.get("players"),list) or not isinstance(d.get("rounds"),list): raise ValueError("invalid scorebook")
 return d
def totals(d):
 t={n:0 for n in d["players"]}
 for rnd in d["rounds"]:
  for n,v in rnd.items():
   if n not in t or not isinstance(v,int): raise ValueError("corrupt round data")
   t[n]+=v
 return sorted(t.items(),key=lambda x:(-x[1],x[0].casefold()))
def save(p,d):
 p.parent.mkdir(parents=True,exist_ok=True); tmp=p.with_suffix(p.suffix+".tmp")
 tmp.write_text(json.dumps(d,ensure_ascii=False,indent=2)+"\n",encoding="utf-8"); tmp.replace(p)
def main():
 a=argparse.ArgumentParser(description=__doc__); a.add_argument("--file",default="scores.json")
 s=a.add_subparsers(dest="cmd",required=True)
 q=s.add_parser("add-player"); q.add_argument("name")
 q=s.add_parser("round"); q.add_argument("scores",nargs="+",help="NAME=POINTS")
 s.add_parser("show"); q=s.add_parser("export"); q.add_argument("output")
 s.add_parser("self-test")
 x=a.parse_args()
 if x.cmd=="self-test":
  assert totals({"players":["A","B"],"rounds":[{"A":3,"B":4}]})==[("B",4),("A",3)]
  print("Self-test passed"); return 0
 p=Path(x.file)
 try: d=read(p)
 except (OSError,ValueError,json.JSONDecodeError) as e: print(e,file=sys.stderr); return 2
 if x.cmd=="add-player":
  n=x.name.strip()
  if not n or any(v.casefold()==n.casefold() for v in d["players"]): print("Empty or duplicate player",file=sys.stderr); return 2
  d["players"].append(n); save(p,d); print("Added",n)
 elif x.cmd=="round":
  r={}
  for item in x.scores:
   if "=" not in item: print("Use NAME=POINTS",file=sys.stderr); return 2
   n,v=item.rsplit("=",1)
   try: v=int(v)
   except ValueError: print("Points must be integers",file=sys.stderr); return 2
   if n not in d["players"] or n in r: print("Unknown or duplicate player",file=sys.stderr); return 2
   r[n]=v
  if set(r)!=set(d["players"]): print("Enter one score for every player",file=sys.stderr); return 2
  d["rounds"].append(r); save(p,d); print("Round saved")
 elif x.cmd=="show":
  for i,(n,v) in enumerate(totals(d),1): print(f"{i:>2}. {n:<24} {v:>6}")
  print("Rounds:",len(d["rounds"]))
 else:
  with open(x.output,"w",newline="",encoding="utf-8") as f:
   w=csv.writer(f); w.writerow(["round","player","points"])
   for i,r in enumerate(d["rounds"],1):
    for n,v in r.items(): w.writerow([i,n,v])
  print("Exported",x.output)
 return 0
if __name__=="__main__": raise SystemExit(main())
