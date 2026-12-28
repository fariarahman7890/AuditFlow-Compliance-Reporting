import argparse
import json
from pathlib import Path
from app.audit import generate,run
def main():
    p=argparse.ArgumentParser();p.add_argument("--rows",type=int,default=1000);p.add_argument("--source");p.add_argument("--output",default="output");a=p.parse_args()
    if a.rows<1:p.error("rows must be positive")
    root=Path(a.output);root.mkdir(parents=True,exist_ok=True)
    source=Path(a.source) if a.source else root/"synthetic.csv"
    if not a.source:generate(source,a.rows)
    print(json.dumps(run(source,root),indent=2))
if __name__=="__main__":main()
