import argparse, json, os, subprocess, sys
from .core import parse_script, build_plan, make_srt, qc_plan, ffmpeg_cmd, probe

def main(argv=None):
    p=argparse.ArgumentParser(prog="shortsseeker",description="Local vertical Shorts pipeline: script -> plan -> captions -> render -> QC. No cloud, no API keys.")
    sub=p.add_subparsers(dest="cmd",required=True)
    a=sub.add_parser("plan",help="script text -> scene plan JSON + SRT captions")
    a.add_argument("script"); a.add_argument("--out",default="plan.json"); a.add_argument("--srt",default="captions.srt"); a.add_argument("--wpm",type=int,default=150)
    b=sub.add_parser("render",help="plan + images (+ optional voiceover audio) -> 1080x1920 MP4 via FFmpeg")
    b.add_argument("plan"); b.add_argument("--images",nargs="+",required=True); b.add_argument("--audio"); b.add_argument("--srt",default="captions.srt"); b.add_argument("--out",default="short.mp4")
    c=sub.add_parser("qc",help="check a plan or a rendered MP4")
    c.add_argument("path"); c.add_argument("--max-seconds",type=float,default=60)
    args=p.parse_args(argv)
    if args.cmd=="plan":
        scenes=parse_script(open(args.script,encoding="utf-8").read())
        plan=build_plan(scenes,args.wpm)
        json.dump(plan,open(args.out,"w",encoding="utf-8"),indent=2,ensure_ascii=False)
        open(args.srt,"w",encoding="utf-8").write(make_srt(plan))
        print(f"{len(plan['scenes'])} scenes, {plan['total_seconds']}s total -> {args.out}, {args.srt}")
        for i in qc_plan(plan): print("QC:",i)
        return 0
    if args.cmd=="render":
        plan=json.load(open(args.plan,encoding="utf-8"))
        if len(args.images)!=len(plan["scenes"]):
            print(f"need {len(plan['scenes'])} images, got {len(args.images)}"); return 2
        cmd=ffmpeg_cmd(plan,args.images,args.audio,args.srt,args.out)
        print(" ".join(cmd))
        return subprocess.run(cmd).returncode
    if args.cmd=="qc":
        if args.path.endswith(".json"):
            issues=qc_plan(json.load(open(args.path,encoding="utf-8")),args.max_seconds)
            print("\n".join(issues) if issues else "QC OK")
            return 2 if issues else 0
        info=probe(args.path); print(json.dumps(info,indent=2))
        return 0 if "error" not in info else 2
if __name__=="__main__":
    sys.exit(main())
