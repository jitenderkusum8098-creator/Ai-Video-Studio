from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from pathlib import Path
import subprocess, uuid, shutil, os, json, re

app = FastAPI(title="JX AI Video Studio")
BASE = Path("/tmp")
UPLOADS, OUTPUTS = BASE / "jx_uploads", BASE / "jx_outputs"
UPLOADS.mkdir(exist_ok=True)
OUTPUTS.mkdir(exist_ok=True)

PAGE = """<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>JX AI Video Studio</title><style>
*{box-sizing:border-box}body{margin:0;background:#0b0d10;color:#f5f5f5;font:15px Arial}.wrap{max-width:850px;margin:25px auto;padding:18px}.panel{background:#171a20;border:1px solid #333943;border-radius:18px;padding:22px;margin:16px 0}.gold{color:#dfc274}h1{margin:8px 0}p{color:#aaa;line-height:1.5}label{display:block;margin:15px 0 7px;color:#ddd}input,select{width:100%;padding:12px;border-radius:9px;background:#0c0e12;color:white;border:1px solid #414650}button{width:100%;padding:15px;margin-top:20px;background:#d9b65d;border:0;border-radius:10px;font-weight:bold;font-size:16px}#status{margin-top:18px;white-space:pre-wrap}video{width:100%;margin-top:15px}.hint{font-size:12px;color:#999}a{color:#e4c56c}</style></head><body><main class="wrap"><div class="gold">JX AI VIDEO STUDIO</div><h1>Apni photos aur videos se film banayein</h1><p>Browser-based video maker • Reference video se basic cuts aur shot duration analysis</p><form class="panel" id="f">
<label>Photos upload karein</label><input type="file" name="photos" accept="image/*" multiple required><div class="hint">JPG, PNG, WEBP — maximum 30 photos</div>
<label>Reference video (optional)</label><input type="file" name="reference" accept="video/*">
<label>Apni video clip (optional)</label><input type="file" name="clip" accept="video/*">
<label>Video format</label><select name="ratio"><option value="9:16">9:16 Reels / Shorts</option><option value="16:9">16:9 YouTube</option><option value="1:1">1:1 Square</option></select>
<label>Title (optional)</label><input name="title" maxlength="80" placeholder="Your video title">
<label>Photo duration (seconds)</label><select name="seconds"><option>3</option><option selected>4</option><option>5</option><option>6</option></select>
<button id="go">Create Video</button><div id="status"></div></form><p class="hint">Initial cloud MVP: reference se basic duration/cut analysis aur photo montage. Full AI story understanding, generative motion, automatic voice/music abhi included nahi.</p></main><script>
const f=document.getElementById('f'),b=document.getElementById('go'),s=document.getElementById('status');f.onsubmit=async e=>{e.preventDefault();b.disabled=true;b.textContent='Video ban raha hai…';s.textContent='Upload aur rendering chal rahi hai. Tab band na karein.';try{let r=await fetch('/create',{method:'POST',body:new FormData(f)}),j=await r.json();if(!r.ok)throw Error(j.detail||'Render failed');s.innerHTML='Video ready! <a href="'+j.download+'">Download MP4</a><video controls src="'+j.download+'"></video><p>'+j.note+'</p>'}catch(x){s.textContent='Error: '+x.message}finally{b.disabled=false;b.textContent='Create Video'}};</script></body></html>"""

def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError((p.stderr or p.stdout)[-1800:])
    return p.stdout

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE

@app.get("/healthz")
def health():
    return {"ok": True, "service": "JX AI Video Studio"}

@app.get("/download/{name}")
def download(name: str):
    if not re.fullmatch(r"[a-f0-9]+_jx\.mp4", name):
        raise HTTPException(404, "File not found")
    path = OUTPUTS / name
    if not path.exists():
        raise HTTPException(404, "Temporary output expired")
    return FileResponse(path, media_type="video/mp4", filename=name)

@app.post("/create")
async def create(photos: list[UploadFile] = File(...), reference: UploadFile | None = File(None),
                 clip: UploadFile | None = File(None), ratio: str = Form("9:16"),
                 title: str = Form(""), seconds: int = Form(4)):
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        raise HTTPException(500, "FFmpeg unavailable")
    if not photos or len(photos) > 30:
        raise HTTPException(400, "1 se 30 photos upload karein")
    job = uuid.uuid4().hex[:12]
    work = UPLOADS / job
    work.mkdir(parents=True, exist_ok=True)
    w,h = {"9:16":(720,1280), "16:9":(1280,720), "1:1":(1080,1080)}.get(ratio,(720,1280))
    seconds = max(2,min(8,seconds))
    parts=[]
    try:
        for i, upload in enumerate(photos):
            ext=Path(upload.filename or "").suffix.lower()
            if ext not in {".jpg",".jpeg",".png",".webp"}:
                raise HTTPException(400,"Unsupported photo format")
            src=work/f"photo{i:02d}{ext}"
            data=await upload.read()
            if len(data)>15*1024*1024: raise HTTPException(413,"Each photo must be under 15 MB")
            src.write_bytes(data)
            seg=work/f"segment{i:02d}.mp4"
            vf=f"scale={w*2}:{h*2}:force_original_aspect_ratio=increase,crop={w*2}:{h*2},zoompan=z='min(zoom+0.0018,1.12)':d={seconds*25}:s={w}x{h}:fps=25,setsar=1,format=yuv420p,fade=t=in:st=0:d=0.25,fade=t=out:st={seconds-0.3}:d=0.25"
            run(["ffmpeg","-y","-loop","1","-i",str(src),"-vf",vf,"-t",str(seconds),"-an","-c:v","libx264","-preset","ultrafast","-pix_fmt","yuv420p",str(seg)])
            parts.append(seg)
        note="Reference video nahi diya gaya."
        if reference and reference.filename:
            ext=Path(reference.filename).suffix.lower()
            if ext not in {".mp4",".mov",".mkv",".webm",".m4v",".avi"}: raise HTTPException(400,"Unsupported reference video")
            rp=work/f"reference{ext}"
            data=await reference.read()
            if len(data)>150*1024*1024: raise HTTPException(413,"Reference video must be under 150 MB")
            rp.write_bytes(data)
            meta=json.loads(run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height","-of","json",str(rp)]))
            vs=next((x for x in meta.get("streams",[]) if x.get("codec_type")=="video"),{})
            dur=float(meta.get("format",{}).get("duration",0) or 0)
            cuts=subprocess.run(["ffmpeg","-hide_banner","-i",str(rp),"-vf","select='gt(scene,0.30)',showinfo","-an","-f","null","-"],capture_output=True,text=True)
            n=len(re.findall(r"pts_time:",cuts.stderr))
            avg=round(dur/max(1,n+1),1) if dur else seconds
            note=f"Reference: {vs.get('width','?')}x{vs.get('height','?')}, {round(dur,1)} sec, approx {n} cuts, average shot {avg} sec. Montage photo duration: {seconds} sec."
        if clip and clip.filename:
            ext=Path(clip.filename).suffix.lower()
            if ext not in {".mp4",".mov",".mkv",".webm",".m4v",".avi"}: raise HTTPException(400,"Unsupported clip format")
            cp=work/f"clip-source{ext}"
            data=await clip.read()
            if len(data)>150*1024*1024: raise HTTPException(413,"Video clip must be under 150 MB")
            cp.write_bytes(data)
            seg=work/"clip.mp4"
            run(["ffmpeg","-y","-i",str(cp),"-vf",f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},fps=25,setsar=1,format=yuv420p","-an","-c:v","libx264","-preset","ultrafast",str(seg)])
            parts.append(seg)
        listing=work/"concat.txt"
        listing.write_text("".join("file '"+p.as_posix()+"'\n" for p in parts))
        out=f"{job}_jx.mp4"
        dest=OUTPUTS/out
        run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c","copy",str(dest)])
        if title.strip():
            safe=title.strip().replace("\\","").replace("'","\\'").replace(":","\\:")
            tmp=OUTPUTS/f"{job}_title.mp4"
            run(["ffmpeg","-y","-i",str(dest),"-vf",f"drawtext=text='{safe}':fontcolor=white:fontsize=42:box=1:boxcolor=black@0.35:boxborderw=12:x=(w-text_w)/2:y=h*0.10","-c:v","libx264","-preset","ultrafast","-an",str(tmp)])
            dest.unlink(missing_ok=True)
            tmp.rename(dest)
        return {"download":f"/download/{out}","note":note}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(500,str(exc)[-1500:])
    finally:
        shutil.rmtree(work,ignore_errors=True)
