"""Corte vertical no visual Forjados. uso: python3 corte.py src.mp4 "a-b,c-d" "GANCHO com <span>destaque</span>" saida.mp4"""
import sys, subprocess, os
src, segs, hook, out = sys.argv[1:5]
# 5º argumento opcional: recorte próprio (ex.: vídeo horizontal com faixa preta "crop=600:956:240:482")
PRE = ((sys.argv[5] + ",") if len(sys.argv) > 5 else "scale=1080:1920,crop=1080:1500:0:150,") + "scale=w='trunc(min(778,iw*1080/ih)/2)*2':h='trunc(min(1080,ih*778/iw)/2)*2',pad=778:1080:(ow-iw)/2:(oh-ih)/4:black"
W = os.path.dirname(os.path.abspath(out)); OV = os.path.abspath(out)[:-4] + '_overlay';  # um por saída: renders em paralelo não se misturam
 SCR = '/home/user/forjados-podcast/producao/scripts'
html = open(''+os.path.join(os.path.dirname(os.path.abspath(__file__)),'overlay.html')+'').read()
import re
html = re.sub(r'<div class="hook">.*?</div>', f'<div class="hook">{hook}</div>', html, flags=re.S)
html = html.replace(' · @ernestoreisfh', '')
open(OV + '.html', 'w').write(html)
subprocess.run(['node', ''+os.path.join(os.path.dirname(os.path.abspath(__file__)),'render.js')+'', OV + '.html', OV + '.png'], check=True, cwd=SCR)
S = [tuple(map(float, x.split('-'))) for x in segs.split(',')]
f = ''; cat = ''
for i, (a, b) in enumerate(S):
    f += f"[0:v]trim={a}:{b},setpts=PTS-STARTPTS[v{i}];[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.06,afade=t=out:st={b-a-0.08:.2f}:d=0.08[a{i}];"
    cat += f"[v{i}][a{i}]"
dur = sum(b - a for a, b in S)
f += f"{cat}concat=n={len(S)}:v=1:a=1[vc][ac];"
f += f"[vc]{PRE},hue=s=0,eq=contrast=1.12:brightness=-0.03,setsar=1,fps=30[v];color=black:s=1080x1920:r=30[bg];[bg][v]overlay=151:600:shortest=1[c];[c][1:v]overlay=0:0,format=yuv420p[o];"
f += f"[ac]afade=t=out:st={dur-0.4:.2f}:d=0.4,loudnorm=I=-14:TP=-1.5[a]"
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', src, '-i', OV + '.png', '-filter_complex', f, '-map', '[o]', '-map', '[a]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-maxrate', '3500k', '-bufsize', '7M', '-c:a', 'aac', '-b:a', '160k', '-ar', '44100', '-movflags', '+faststart', out], check=True)
print('ok', out, round(dur, 1))
