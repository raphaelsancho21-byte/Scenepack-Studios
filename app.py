import os, uuid, shutil, subprocess, zipfile
from pathlib import Path
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import HTMLResponse, FileResponse
from scenedetect import detect, ContentDetector
import cv2, torch, open_clip
from PIL import Image

app=FastAPI()
BASE=Path("dados"); BASE.mkdir(exist_ok=True)
device="cuda" if torch.cuda.is_available() else "cpu"
model,_,transform=open_clip.create_model_and_transforms("ViT-B-32",pretrained="laion2b_s34b_b79k")
model=model.to(device).eval()
def image_embedding(im):
    with torch.no_grad(): return torch.nn.functional.normalize(model.encode_image(transform(im).unsqueeze(0).to(device)),dim=-1)
@app.get("/",response_class=HTMLResponse)
def home():
    return """<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>ScenePack Studios</title><style>body{background:#10111a;color:#eee;font:17px Arial;max-width:750px;margin:60px auto;padding:20px}h1{color:#a78bfa}form{display:grid;gap:20px;background:#1c1d29;padding:30px;border-radius:20px}input,button{padding:12px;border-radius:8px;border:0}button{background:#8b5cf6;color:white;cursor:pointer}</style><h1>ScenePack Studios</h1><p>Extraia cenas dos episódios por semelhança visual.</p><form id="f"><label>1. Escolha os episódios MP4</label><input name="videos" type="file" accept="video/mp4" multiple required><label>2. Foto de referência do personagem</label><input name="reference" type="file" accept="image/*" required><label>3. Sensibilidade (menor inclui mais cenas)</label><input name="threshold" type="number" min="0" max="1" step=".01" value=".25"><button>Processar cenas</button></form><p id="status"></p><a id="download"></a><script>f.onsubmit=async e=>{e.preventDefault();status.textContent='Processando, aguarde...';download.textContent='';try{let r=await fetch('/process',{method:'POST',body:new FormData(f)});if(!r.ok)throw Error(await r.text());let b=await r.blob();download.href=URL.createObjectURL(b);download.download='scenepack.zip';download.textContent='Baixar scenepack';status.textContent='Concluído!'}catch(e){status.textContent=e.message}}</script></html>"""
@app.post("/process")
async def process(videos:list[UploadFile]=File(...),reference:UploadFile=File(...),threshold:float=Form(.25)):
    if not 0<=threshold<=1: raise ValueError("Sensibilidade inválida")
    work=BASE/uuid.uuid4().hex; work.mkdir()
    ref=work/"ref"; 
    with ref.open("wb") as f: shutil.copyfileobj(reference.file,f)
    target=image_embedding(Image.open(ref).convert("RGB"))
    clips=[]
    for idx,video in enumerate(videos):
        src=work/f"ep{idx}.mp4"
        with src.open("wb") as f: shutil.copyfileobj(video.file,f)
        cap=cv2.VideoCapture(str(src))
        for scene in detect(str(src),ContentDetector()):
            a,b=scene[0].get_seconds(),scene[1].get_seconds()
            scores=[]
            for t in (a+(b-a)*.25,(a+b)/2,a+(b-a)*.75):
                cap.set(cv2.CAP_PROP_POS_MSEC,t*1000); ok,frame=cap.read()
                if ok: scores.append((image_embedding(Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)))@target.T).item())
            if scores and max(scores)>=threshold:
                out=work/f"clip{len(clips):04}.mp4"
                subprocess.run(["ffmpeg","-y","-ss",str(a),"-i",str(src),"-t",str(b-a),"-vf","scale=-2:1080:force_original_aspect_ratio=decrease","-c:v","libx264","-c:a","aac",str(out)],check=True,capture_output=True)
                clips.append(out)
        cap.release()
    if not clips: return {"message":"Nenhuma cena encontrada. Tente reduzir a sensibilidade."}
    archive=work/"scenepack.zip"
    with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as z:
        for clip in clips:z.write(clip,clip.name)
    return FileResponse(archive,filename="scenepack.zip")
