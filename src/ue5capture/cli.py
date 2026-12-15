import argparse
import json

from .capture import capture
from .config import load_config
from .demo import fixture
from .inspect import gallery,validate


def main():
    parser=argparse.ArgumentParser(description="Explicit multi-view capture and local inspection")
    commands=parser.add_subparsers(dest="command",required=True)
    p=commands.add_parser("plan",help="Validate and print a configuration; no simulator connection")
    p.add_argument("config")
    p=commands.add_parser("capture",help="Move a simulator camera and capture into a new directory")
    p.add_argument("config");p.add_argument("--output",required=True)
    p=commands.add_parser("fixture",help="Generate self-authored analytic sample data; not UE rendering")
    p.add_argument("--output",required=True)
    for name in ("validate","gallery"):
        p=commands.add_parser(name);p.add_argument("root")
    args=parser.parse_args()
    try:
        if args.command=="plan":
            config=load_config(args.config)
            print(json.dumps({"views":config["views"],"coordinate_system":config["coordinate_system"],"simulator_connected":False},indent=2))
        elif args.command=="capture":
            result=capture(load_config(args.config),args.output)
            print(json.dumps({"status":result["status"],"views":len(result["views"])},indent=2))
        elif args.command=="fixture":
            print(fixture(args.output))
        elif args.command=="gallery":
            print(gallery(args.root))
        else:
            result=validate(args.root);print(json.dumps(result,indent=2))
            if not result["passed"]:
                raise SystemExit(2)
    except (OSError,ValueError,RuntimeError,ImportError) as exc:
        parser.exit(1,str(exc)+"\n")


if __name__=="__main__":
    main()
