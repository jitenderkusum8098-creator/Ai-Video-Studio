from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from pathlib import Path
import subprocess, uuid, shutil, json, re, os, urllib.request, urllib.parse

app=FastAPI(title="JX AI Video Studio")
ROOT=Path("/tmp"); UP=ROOT/"jx_uploads"; OUT=ROOT/"jx_outputs"
UP.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)
PAGE="""<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>JX AI Video Studio</title><style>
*{box-sizing:border-box}body{margin:0;background:#0b0d10;color:#f5f5f5;font:15px Arial}.wrap{max-width:900px;margin:24px auto;padding:18px}.panel{background:#171a20;border:1px solid #343943;border-radius:18px;padding:22px;margin:16px 0}.gold{color:#dfc274}h1{margin:8px 0}h2{font-size:18px;color:#e5c875;margin:22px 0 8px}p{color:#aaa;line-height:1.5}label{display:block;margin:14px 0 7px;color:#ddd}input,select{width:100%;padding:12px;border-radius:9px;background:#0c0e12;color:white;border:1px solid #414650}button{width:100%;padding:15px;margin-top:20px;background:#d9b65d;border:0;border-radius:10px;font-weight:bold;font-size:16px}button:disabled{opacity:.6}#status{margin-top:18px;white-space:pre-wrap}video{width:100%;margin-top:15px}.hint{font-size:12px;color:#999}.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:600px){.grid{grid-template-columns:1fr}}a{color:#e4c56c}</style></head><body><main class="wrap"><div class="gold">JX AI VIDEO STUDIO</div><h1>Professional AI Video Studio</h1><p>Motion • Free AI Voice • Free Stock B-roll • Text • Transitions • Cinematic Look • Music</p><form class="panel" id="f">
<h2>1. Media</h2><label>Main photos</label><input type="file" name="photos" accept="image/*" multiple required><label>B-roll video clips (optional)</label><input type="file" name="broll" accept="video/*" multiple><label>Reference video analysis (optional)</label><input type="file" name="reference" accept="video/*"><label>Background music (optional)</label><input type="file" name="music" accept="audio/*"><label>Voice-over / narration audio (optional)</label><input type="file" name="voiceover" accept="audio/*"><label>Free AI voice narration text (Hindi/English)</label><input name="narration_text" maxlength="3000" placeholder="Type the words you want the voice to speak"><label>Voice language</label><select name="narration_voice"><option value="hi">Hindi</option><option value="en">English</option><option value="es">Spanish</option><option value="fr">French</option></select><label>Free stock B-roll search (Creative Commons / public-domain archive)</label><input name="stock_query" maxlength="100" placeholder="e.g. mountains, city, travel, nature">
<h2>2. Motion & Format</h2><div class="grid"><div><label>Format</label><select name="ratio"><option>9:16</option><option>16:9</option><option>1:1</option></select></div><div><label>Photo duration</label><select name="seconds"><option>3</option><option selected>4</option><option>5</option><option>6</option></select></div><div><label>Motion</label><select name="motion"><option value="zoom_in">Cinematic Zoom In</option><option value="zoom_out">Zoom Out</option><option value="pan">Pan</option><option value="none">No Motion</option></select></div><div><label>Transition</label><select name="transition"><option value="fade">Fade In / Out</option><option value="cut">Clean Cut</option></select></div></div>
<h2>3. Text & Colour</h2><label>Main title</label><input name="title" maxlength="100" placeholder="Your video title"><label>Subtitle / tagline</label><input name="subtitle" maxlength="140" placeholder="Optional tagline"><div class="grid"><div><label>Title rendering</label><select name="title_mode"><option value="standard">2D / Cinematic</option><option value="3d">Real 3D Extruded Title (Blender)</option></select><label>Text style</label><select name="text_style"><option value="cinematic">Cinematic</option><option value="bold">Bold</option><option value="minimal">Minimal</option><option value="3d">3D-style Shadow</option></select></div><div><label>Text animation</label><select name="text_animation"><option value="fade">Fade In</option><option value="slide">Slide In</option><option value="static">Static</option></select></div><div><label>Colour grading</label><select name="look"><option value="natural">Natural</option><option value="cinematic">Cinematic Contrast</option><option value="warm">Warm Golden</option><option value="cool">Cool Blue</option><option value="bw">Black & White</option></select></div><div><label>Visual FX</label><select name="visual_fx"><option value="none">None</option><option value="vignette">Cinematic Vignette</option><option value="grain">Film Grain</option><option value="sharp">Sharpen</option><option value="dream">Soft Dream</option></select></div></div>
<h2>4. Audio & Export</h2><div class="grid"><div><label>Music volume</label><select name="music_volume"><option value=".15">15% Soft</option><option value=".30" selected>30% Balanced</option><option value=".5">50% Loud</option></select></div><div><label>Render quality</label><select name="quality"><option value="fast">Fast</option><option value="high" selected>High Quality</option></select></div></div><button id="go">Create Professional Video</button><div id="status"></div></form><p class="hint">Available: motion, animated titles, Blender-rendered animated 3D extruded titles, colour looks, vignette, film grain, sharpen, soft-focus FX, uploaded B-roll, music and uploaded voice-over. Free Hindi/English narration and Creative Commons/public-domain archive B-roll search are built in (internet connection required). True 3D scene compositing still requires a dedicated 3D renderer.</p></main><script>const f=document.getElementById('f'),b=document.getElementById('go'),s=document.getElementById('status');f.onsubmit=async e=>{e.preventDefault();b.disabled=true;b.textContent='Rendering…';s.textContent='Video render ho raha hai. Tab band na karein.';try{const r=await fetch('/create',{method:'POST',body:new FormData(f)}),j=await r.json();if(!r.ok)throw Error(j.detail||'Render failed');s.innerHTML='Video ready! <a href="'+j.download+'">Download MP4</a><video controls src="'+j.download+'"></video><p>'+j.note+'</p>'}catch(x){s.textContent='Error: '+x.message}finally{b.disabled=false;b.textContent='Create Professional Video'}};</script></body></html>"""
VEXT={".mp4",".mov",".mkv",".webm",".m4v",".avi"}; IEXT={".jpg",".jpeg",".png",".webp"}; AEXT={".mp3",".wav",".m4a",".aac",".ogg",".flac"}
def run(a):
 p=subprocess.run(a,capture_output=True,text=True)
 if p.returncode: raise RuntimeError((p.stderr or p.stdout)[-1800:])
 return p.stdout
async def save(u,p,exts,limit):
 e=Path(u.filename or "").suffix.lower()
 if e not in exts: raise HTTPException(400,"Unsupported file format")
 d=await u.read()
 if not d: raise HTTPException(400,"Empty upload")
 if len(d)>limit: raise HTTPException(413,"File is too large")
 p.write_bytes(d); return p
def vf(w,h,motion,look,fade,dur,photo,visual_fx):
 f=[f"scale={w*2}:{h*2}:force_original_aspect_ratio=increase",f"crop={w*2}:{h*2}"]
 if photo:
  n=dur*25
  if motion=="zoom_out": f += [f"zoompan=z='max(zoom-0.0009,1.0)':d={n}:s={w}x{h}:fps=25"]
  elif motion=="pan": f += [f"zoompan=z='1.10':x='(iw-iw/zoom)*on/{n}':y='(ih-ih/zoom)/2':d={n}:s={w}x{h}:fps=25"]
  elif motion=="none": f += [f"scale={w}:{h}","fps=25"]
  else: f += [f"zoompan=z='min(zoom+0.0018,1.12)':d={n}:s={w}x{h}:fps=25"]
 else: f += [f"scale={w}:{h}:force_original_aspect_ratio=increase",f"crop={w}:{h}","fps=25"]
 if look=="cinematic": f+=["eq=contrast=1.12:saturation=1.12:brightness=-0.015"]
 elif look=="warm": f+=["colorbalance=rs=0.08:gs=0.02:bs=-0.06","eq=saturation=1.12:contrast=1.05"]
 elif look=="cool": f+=["colorbalance=rs=-0.05:gs=0.01:bs=0.08"]
 elif look=="bw": f+=["hue=s=0","eq=contrast=1.08"]
 if visual_fx=="vignette": f+=["vignette=PI/5"]
 elif visual_fx=="grain": f+=["noise=alls=8:allf=t"]
 elif visual_fx=="sharp": f+=["unsharp=5:5:0.8:3:3:0.4"]
 elif visual_fx=="dream": f+=["gblur=sigma=0.35"]
 f+=["setsar=1","format=yuv420p"]
 if fade=="fade": f+=["fade=t=in:st=0:d=0.25",f"fade=t=out:st={max(.1,dur-.3)}:d=.25"]
 return ",".join(f)
@app.get("/",response_class=HTMLResponse)
def home(): return PAGE
@app.get("/healthz")
def health(): return {"ok":True,"service":"JX AI Video Studio","version":"2.0"}
@app.get("/download/{name}")
def download(name:str):
 if not re.fullmatch(r"[a-f0-9]+_jx\.mp4",name): raise HTTPException(404,"Not found")
 p=OUT/name
 if not p.exists(): raise HTTPException(404,"Temporary output expired")
 return FileResponse(p,media_type="video/mp4",filename=name)
@app.post("/create")
async def create(photos:list[UploadFile]=File(...),broll:list[UploadFile]=File([]),narration_text:str=Form(""),narration_voice:str=Form("hi"),stock_query:str=Form(""),reference:UploadFile|None=File(None),music:UploadFile|None=File(None),voiceover:UploadFile|None=File(None),ratio:str=Form("9:16"),seconds:int=Form(4),motion:str=Form("zoom_in"),transition:str=Form("fade"),look:str=Form("natural"),title:str=Form(""),subtitle:str=Form(""),text_style:str=Form("cinematic"),title_mode:str=Form("standard"),text_animation:str=Form("fade"),visual_fx:str=Form("none"),music_volume:float=Form(.3),quality:str=Form("high")):
 if not shutil.which("ffmpeg") or not shutil.which("ffprobe"): raise HTTPException(500,"FFmpeg unavailable")
 if not photos or len(photos)>30 or len(broll)>8: raise HTTPException(400,"Upload 1-30 photos and up to 8 B-roll clips")
 if ratio not in {"9:16","16:9","1:1"} or motion not in {"zoom_in","zoom_out","pan","none"} or transition not in {"fade","cut"} or look not in {"natural","cinematic","warm","cool","bw"} or text_animation not in {"fade","slide","static"} or visual_fx not in {"none","vignette","grain","sharp","dream"}: raise HTTPException(400,"Invalid settings")
 job=uuid.uuid4().hex[:12]; work=UP/job; work.mkdir(parents=True,exist_ok=True); w,h={"9:16":(720,1280),"16:9":(1280,720),"1:1":(1080,1080)}[ratio]; seconds=max(2,min(8,seconds)); preset="ultrafast" if quality=="fast" else "medium"; parts=[]; notes=[]
 try:
  for i,u in enumerate(photos):
   e=Path(u.filename or "").suffix.lower(); src=await save(u,work/f"p{i}{e}",IEXT,15*1024*1024); seg=work/f"p{i}.mp4"
   run(["ffmpeg","-y","-loop","1","-i",str(src),"-vf",vf(w,h,motion,look,transition,seconds,True,visual_fx),"-t",str(seconds),"-an","-c:v","libx264","-preset",preset,"-crf","21","-pix_fmt","yuv420p","-r","25",str(seg)]); parts.append(seg)
  # Free speech synthesis via gTTS; no paid API key required.
  if narration_text.strip():
   if narration_voice not in {"hi","en","es","fr"}: raise HTTPException(400,"Invalid narration language")
   try:
    from gtts import gTTS
    gTTS(text=narration_text.strip(),lang=narration_voice,slow=False).save(str(work/"ai_voice.mp3"))
   except Exception as ex: raise HTTPException(502,"Free text-to-speech failed (network required): "+str(ex)[:250])
   voiceover=UploadFile(filename="ai_voice.mp3",file=open(work/"ai_voice.mp3","rb"))
   notes.append("Free AI-style narration generated")
  # Free archive footage search. Only download files with a Creative Commons/public-domain licence.
  if stock_query.strip():
   q=urllib.parse.quote('mediatype:movies AND title:('+stock_query.strip()+')')
   search_url="https://archive.org/advancedsearch.php?q="+q+"&fl[]=identifier&fl[]=title&fl[]=licenseurl&rows=8&page=1&output=json"
   try:
    req=urllib.request.Request(search_url,headers={"User-Agent":"JX-AI-Video-Studio/1.0"})
    with urllib.request.urlopen(req,timeout=30) as resp: docs=json.loads(resp.read().decode()).get("response",{}).get("docs",[])
    chosen=None
    for doc in docs:
     lic=(doc.get("licenseurl") or "").lower()
     # Permit only licences suitable for reuse and editing; reject NC and ND variants.
     allowed=("creativecommons.org/licenses/by/4.0","creativecommons.org/licenses/by/3.0","creativecommons.org/licenses/by-sa/4.0","creativecommons.org/licenses/by-sa/3.0","creativecommons.org/publicdomain/zero/1.0","creativecommons.org/publicdomain/mark/1.0")
     if not any(x in lic for x in allowed): continue
     ident=doc.get("identifier")
     if not ident: continue
     meta_req=urllib.request.Request("https://archive.org/metadata/"+urllib.parse.quote(ident),headers={"User-Agent":"JX-AI-Video-Studio/1.0"})
     with urllib.request.urlopen(meta_req,timeout=30) as resp: meta=json.loads(resp.read().decode())
     candidates=[f for f in meta.get("files",[]) if f.get("name","").lower().endswith(".mp4") and int(f.get("size",0) or 0)<200*1024*1024]
     if candidates:
      chosen=(ident,sorted(candidates,key=lambda f:int(f.get("size",0) or 0))[0],doc.get("title","Archive clip"),lic); break
    if not chosen: raise HTTPException(404,"No suitably licensed archive video found. Try another keyword.")
    ident,filemeta,cliptitle,lic=chosen
    clipurl="https://archive.org/download/"+urllib.parse.quote(ident,safe="")+"/"+urllib.parse.quote(filemeta["name"],safe="/")
    with urllib.request.urlopen(urllib.request.Request(clipurl,headers={"User-Agent":"JX-AI-Video-Studio/1.0"}),timeout=120) as resp: (work/"stock.mp4").write_bytes(resp.read())
    broll.append(UploadFile(filename="stock.mp4",file=open(work/"stock.mp4","rb")))
    notes.append("Free licensed archive B-roll: "+str(cliptitle)[:100])
   except HTTPException: raise
   except Exception as ex: raise HTTPException(502,"Free archive search failed: "+str(ex)[:250])
  for i,u in enumerate(broll):
   e=Path(u.filename or "").suffix.lower(); src=await save(u,work/f"b{i}{e}",VEXT,150*1024*1024); meta=json.loads(run(["ffprobe","-v","error","-show_entries","format=duration","-of","json",str(src)])); dur=min(12,max(2,float(meta.get("format",{}).get("duration",4) or 4))); seg=work/f"b{i}.mp4"
   run(["ffmpeg","-y","-i",str(src),"-vf",vf(w,h,"none",look,transition,dur,False,visual_fx),"-t",str(dur),"-an","-c:v","libx264","-preset",preset,"-crf","21","-pix_fmt","yuv420p","-r","25",str(seg)]); parts.append(seg)
  listing=work/"concat.txt"; listing.write_text("".join("file '"+p.as_posix()+"'\n" for p in parts)); out=f"{job}_jx.mp4"; dest=OUT/out
  run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(listing),"-c:v","libx264","-preset",preset,"-crf","21","-pix_fmt","yuv420p","-r","25","-an",str(dest)])
  if title_mode not in {"standard","3d"}: raise HTTPException(400,"Invalid title mode")
  if title.strip() or subtitle.strip():
   fs=[]
   if title.strip() and title_mode=="3d":
    if not shutil.which("blender"): raise HTTPException(503,"3D title renderer is not installed on this server.")
    frames=work/"3dframes"; frames.mkdir()
    env=os.environ.copy(); env["JX_TITLE"]=title.strip(); env["JX_FRAMES"]=str(frames)
    p=subprocess.run(["blender","--background","--python","/app/render_3d_title.py"],capture_output=True,text=True,env=env,timeout=240)
    if p.returncode: raise HTTPException(500,"3D title render failed: "+(p.stderr or p.stdout)[-700:])
    three=work/"3d_title.mov"
    run(["ffmpeg","-y","-framerate","25","-i",str(frames/"frame_%04d.png"),"-c:v","qtrle","-pix_fmt","argb",str(three)])
    comp=OUT/f"{job}_3d.mp4"
    run(["ffmpeg","-y","-i",str(dest),"-i",str(three),"-filter_complex","[1:v]scale=iw*0.9:ih*0.9[title];[0:v][title]overlay=(W-w)/2:(H-h)/2:format=auto:enable='between(t,0,2)'","-c:v","libx264","-preset",preset,"-crf","21","-pix_fmt","yuv420p","-an",str(comp)])
    dest.unlink(); comp.rename(dest); notes.append("Blender-rendered extruded 3D title animation")
   if title.strip() and title_mode=="standard":
    t=work/"title.txt"; t.write_text(title.strip(),encoding="utf-8"); size=52 if text_style=="bold" else 36 if text_style=="minimal" else 44
    if text_animation=="slide": xpos="(w-text_w)/2-240*(1-min(t/0.8,1))"; alpha="1"
    elif text_animation=="fade": xpos="(w-text_w)/2"; alpha="min(t/0.8,1)"
    else: xpos="(w-text_w)/2"; alpha="1"
    shadow=":shadowcolor=black@0.9:shadowx=4:shadowy=4:borderw=1:bordercolor=white@0.25" if text_style=="3d" else ":shadowcolor=black@0.7:shadowx=2:shadowy=2"
    fs.append(f"drawtext=textfile='{t}':fontcolor=white:fontsize={size}:box=1:boxcolor=black@0.38:boxborderw=14:x='{xpos}':y=h*.12:alpha='{alpha}'{shadow}:enable='between(t,0,5)'")
   if subtitle.strip():
    t=work/"sub.txt"; t.write_text(subtitle.strip(),encoding="utf-8")
    fs.append(f"drawtext=textfile='{t}':fontcolor=white:fontsize=28:box=1:boxcolor=black@.3:boxborderw=10:x=(w-text_w)/2:y=h*.20:enable='between(t,0,7)'")
   if fs:
    tmp=OUT/f"{job}_txt.mp4"; run(["ffmpeg","-y","-i",str(dest),"-vf",",".join(fs),"-c:v","libx264","-preset",preset,"-crf","21","-an",str(tmp)]); dest.unlink(); tmp.rename(dest); notes.append("Title/subtitle applied")
  if (music and music.filename) or (voiceover and voiceover.filename):
   inputs=["-i",str(dest)]; labels=[]; filters=[]
   if music and music.filename:
    e=Path(music.filename or "").suffix.lower(); mp=await save(music,work/f"music{e}",AEXT,50*1024*1024); inputs += ["-stream_loop","-1","-i",str(mp)]; filters.append(f"[1:a]volume={max(0,min(1,music_volume))},afade=t=in:st=0:d=1[m]"); labels.append("[m]"); notes.append("Background music mixed")
   if voiceover and voiceover.filename:
    e=Path(voiceover.filename or "").suffix.lower(); vp=await save(voiceover,work/f"voice{e}",AEXT,50*1024*1024); idx=2 if music and music.filename else 1; filters.append(f"[{idx}:a]volume=1.0[v]"); labels.append("[v]"); notes.append("Voice-over audio mixed")
   filters.append("".join(labels)+f"amix=inputs={len(labels)}:duration=first:dropout_transition=2[aout]"); tmp=OUT/f"{job}_aud.mp4"
   run(["ffmpeg","-y",*inputs,"-filter_complex",";".join(filters),"-map","0:v:0","-map","[aout]","-c:v","copy","-shortest","-c:a","aac","-b:a","192k","-movflags","+faststart",str(tmp)]); dest.unlink(); tmp.rename(dest)
  if broll: notes.append(f"{len(broll)} B-roll clip(s) added after photos")
  if reference and reference.filename:
   e=Path(reference.filename or "").suffix.lower(); rp=await save(reference,work/f"ref{e}",VEXT,150*1024*1024); m=json.loads(run(["ffprobe","-v","error","-show_entries","format=duration:stream=codec_type,width,height","-of","json",str(rp)])); vs=next((x for x in m.get("streams",[]) if x.get("codec_type")=="video"),{}); dur=float(m.get("format",{}).get("duration",0) or 0); notes.append(f"Reference analysed: {vs.get('width','?')}x{vs.get('height','?')}, {dur:.1f}s")
  tmp=OUT/f"{job}_opt.mp4"; run(["ffmpeg","-y","-i",str(dest),"-c","copy","-movflags","+faststart",str(tmp)]); dest.unlink(); tmp.rename(dest)
  return {"download":f"/download/{out}","note":"; ".join(notes) or "Motion, colour look and transition treatment applied."}
 except HTTPException: raise
 except Exception as e: raise HTTPException(500,str(e)[-1500:])
 finally: shutil.rmtree(work,ignore_errors=True)
