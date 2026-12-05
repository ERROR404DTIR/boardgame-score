#!/usr/bin/env python3
"""Track tabletop game scores in a portable local JSON file."""
import argparse, csv, json, sys
from pathlib import Path

def load(path):
    if not path.exists(): return {"players": [], "rounds": []}
    try:
        data=json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data,dict) or not isinstance(data.get("players"),list) or not isinstance(data.get("rounds"),list):
            raise ValueError("invalid scorebook structure")
        return data
    except (OSError, json.JSONDecodeError) as e: raise ValueError(f"cannot read scorebook: {e}")

def save(path,data):
    path.parent.mkdir(parents=True,exist_ok=True)
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    tmp.replace(path)

def standings(data):
    totals={p:0 for p in data["players"]}
    for rnd in data["rounds"]:
        for p,v in rnd.items():
            if p not in totals: raise ValueError(f"unknown player in history: {p}")
            totals[p]+=v
    return sorted(totals.items(),key=lambda x:(-x[1],x[0].casefold()))

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--file",default="scores.json",help="scorebook path")
    sub=ap.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("add-player"); a.add_argument("name")
    r=sub.add_parser("round"); r.add_argument("scores",nargs="+",help="PLAYER=POINTS")
    sub.add_parser("show")
    e=sub.add_parser("export"); e.add_argument("output")
    sub.add_parser("self-test")
    args=ap.parse_args(); path=Path(args.file)
    if args.cmd=="self-test":
        d={"players":["Ada","Lin"],"rounds":[{"Ada":4,"Lin":2},{"Ada":1,"Lin":5}]}
        assert standings(d)==[("Ada",5),("Lin",7)][::-1] or dict(standings(d))=={"Ada":5,"Lin":7}
        print("Self-test passed."); return 0
    try: data=load(path)
    except ValueError as e: print(e,file=sys.stderr); return 2
    if args.cmd=="add-player":
        name=args.name.strip()
        if not name: print("Player name cannot be empty.",file=sys.stderr); return 2
        if any(x.casefold()==name.casefold() for x in data["players"]): print("Player already exists.",file=sys.stderr); return 2
        data["players"].append(name); save(path,data); print(f"Added {name}.")
    elif args.cmd=="round":
        scores={}
        for item in args.scores:
            if "=" not in item: print(f"Expected PLAYER=POINTS: {item}",file=sys.stderr); return 2
            name,value=item.rsplit("=",1)
            try: score=int(value)
            except ValueError: print(f"Invalid integer score: {value}",file=sys.stderr); return 2
            if name not in data["players"] or name in scores: print(f"Unknown or repeated player: {name}",file=sys.stderr); return 2
            scores[name]=score
        if set(scores)!=set(data["players"]): print("Provide exactly one score for every player.",file=sys.stderr); return 2
        data["rounds"].append(scores); save(path,data); print(f"Saved round {len(data['rounds'])}.")
    elif args.cmd=="show":
        for i,(name,total) in enumerate(standings(data),1): print(f"{i:>2}. {name:<24} {total:>6}")
        print(f"Rounds: {len(data['rounds'])}")
    elif args.cmd=="export":
        with open(args.output,"w",newline="",encoding="utf-8") as f:
            w=csv.writer(f); w.writerow(["round","player","points"])
            for i,rnd in enumerate(data["rounds"],1):
                for name,points in rnd.items(): w.writerow([i,name,points])
        print(f"Exported {args.output}")
    return 0

if __name__=="__main__": raise SystemExit(main())
