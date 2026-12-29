from pathlib import Path
import json,base64,shutil,hashlib
p=Path(__file__).parent
html=(p/'src/index.html').read_text()
assets=''
for var,name in [('MILDEMO','military-demo'),('BALANCED','strategic-demo'),('DEMO','demo-scenario'),('SKELETON','campaign-skeleton')]:
    assets+=f'const {var}='+json.dumps(json.loads((p/'data'/f'{name}.json').read_text()),ensure_ascii=True)+';\n'
mapfile=next((p/'maps').glob('*.webp'),None)
assets+='const REFERENCE='+json.dumps('data:image/webp;base64,'+base64.b64encode(mapfile.read_bytes()).decode() if mapfile else '')+';\n'
script=assets+'\n'.join((p/'src'/f).read_text() for f in ['military.js','reference-provider.js','storage.js','presentation.js','engine.js'])+'\n'+(p/'src/ui.js').read_text().replace('// STRUCTURED CONTROLS',(p/'src/usability.js').read_text()).replace('// MILITARY CONTROLS',(p/'src/military-ui.js').read_text())
page=html.replace('<!-- BUNDLE -->','<script>'+script.replace('</script','<\\/script')+'</script>')
(p/'Luminar.html').write_text(page,encoding='utf-8')
dist=p/'dist';dist.mkdir(exist_ok=True)
page=page.replace('</head>','<link rel="manifest" href="./manifest.webmanifest"><meta name="theme-color" content="#14191e"></head>')
page=page.replace('</body>','<script>if("serviceWorker" in navigator && location.protocol!=="file:")navigator.serviceWorker.register("./service-worker.js").catch(console.warn);</script></body>')
(dist/'index.html').write_text(page,encoding='utf-8')
for f in ['manifest.webmanifest','service-worker.js','icon-192.png','icon-512.png']:
    if (p/'assets'/f).exists():shutil.copyfile(p/'assets'/f,dist/f)
worker=dist/'service-worker.js'
worker.write_text(worker.read_text().replace('luminar-shell-v0.5.0','luminar-shell-'+hashlib.sha256(page.encode()).hexdigest()[:16]))
