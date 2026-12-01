"""Lista os vídeos recentes de @ernestoreisfh que ainda não viraram corte.
uso: python3 buscar_ernesto.py [n=20]  -> imprime JSON [{id, url, duracao, data, texto}] do mais novo ao mais antigo"""
import json, os, subprocess, sys, datetime
R = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
usados = json.load(open(os.path.join(R, 'producao', 'cortes_usados.json')))
n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
d = json.loads(subprocess.run(['yt-dlp', '--flat-playlist', '--playlist-end', str(n), '-J', 'https://www.tiktok.com/@ernestoreisfh'],
                              capture_output=True, text=True, timeout=300).stdout)
out = []
for e in d.get('entries', []):
    if e['id'] in usados: continue
    out.append({'id': e['id'], 'url': f"https://www.tiktok.com/@ernestoreisfh/video/{e['id']}", 'duracao': e.get('duration'),
                'data': datetime.datetime.fromtimestamp(e.get('timestamp') or 0).strftime('%Y-%m-%d'), 'texto': (e.get('title') or '')[:200]})
print(json.dumps(out, ensure_ascii=False, indent=1))
