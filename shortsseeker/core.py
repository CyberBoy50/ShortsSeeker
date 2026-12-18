import json, os, re, shutil, subprocess

def parse_script(text):
    scenes=[]
    for block in re.split(r"\n\s*\n", text.strip()):
        lines=[l.strip() for l in block.splitlines() if l.strip()]
        if not lines: continue
        caption=lines[0]
        voice=" ".join(lines[1:]) if len(lines)>1 else lines[0]
        scenes.append({"caption":caption,"voice":voice})
    return scenes

def estimate_seconds(voice, wpm=150):
    words=max(1,len(voice.split()))
    return max(2.0, round(words/(wpm/60),2))

def build_plan(scenes, wpm=150):
    t=0.0; plan=[]
    for i,s in enumerate(scenes,1):
        dur=estimate_seconds(s["voice"],wpm)
        plan.append({"index":i,"caption":s["caption"],"voice":s["voice"],"start":round(t,2),"duration":dur,"end":round(t+dur,2)})
        t+=dur
    return {"scenes":plan,"total_seconds":round(t,2),"width":1080,"height":1920}

def srt_time(sec):
    ms=int(round(sec*1000)); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"

def make_srt(plan):
    out=[]
    for s in plan["scenes"]:
        out.append(f"{s['index']}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['caption']}\n")
    return "\n".join(out)

def qc_plan(plan, max_seconds=60):
    issues=[]
    if not plan["scenes"]: issues.append("no scenes")
    if plan["total_seconds"]>max_seconds: issues.append(f"too long: {plan['total_seconds']}s > {max_seconds}s")
    for s in plan["scenes"]:
        if len(s["caption"])>90: issues.append(f"scene {s['index']} caption too long ({len(s['caption'])} chars)")
        if not s["voice"].strip(): issues.append(f"scene {s['index']} has no voice line")
    return issues

def ffmpeg_cmd(plan, images, audio, srt_path, out_path):
    cmd=["ffmpeg","-y"]
    for img,s in zip(images,plan["scenes"]):
        cmd+=["-loop","1","-t",str(s["duration"]),"-i",img]
    if audio: cmd+=["-i",audio]
    n=len(images)
    filt="".join(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30[v{i}];" for i in range(n))
    filt+="".join(f"[v{i}]" for i in range(n))+f"concat=n={n}:v=1:a=0[vcat];[vcat]subtitles={srt_path}[vout]"
    cmd+=["-filter_complex",filt,"-map","[vout]"]
    if audio: cmd+=["-map",f"{n}:a","-c:a","aac","-shortest"]
    cmd+=["-c:v","libx264","-pix_fmt","yuv420p",out_path]
    return cmd

def probe(path):
    if not shutil.which("ffprobe"): return {"error":"ffprobe not found"}
    r=subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-show_entries","stream=codec_type,codec_name,width,height","-of","json",path],capture_output=True,text=True)
    if r.returncode!=0: return {"error":r.stderr.strip()[:300]}
    return json.loads(r.stdout)
