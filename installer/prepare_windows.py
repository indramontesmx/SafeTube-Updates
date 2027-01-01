from pathlib import Path
import sys
p=Path('source/SafeTube.py')
s=p.read_text(encoding='utf-8')
def replace(a,b):
 global s
 if a not in s: raise RuntimeError('Missing patch target: '+a)
 s=s.replace(a,b,1)
replace('VERSION="0.5.4"', 'VERSION="'+sys.argv[1]+'"')
replace('root=tk.Tk(); root.withdraw()', 'root=tk.Tk(); root.withdraw(); root.iconbitmap(str(BASE/"SafeTube.ico"))')
replace("    try:\n     req=urllib.request.Request('https://api.github.com/repos/indramontesmx/SafeTube-Updates/contents/latest.json?ref=main'", """    if getattr(sys,'frozen',False):
     headers={'User-Agent':'SafeTube/'+VERSION,'Cache-Control':'no-cache','Accept':'application/vnd.github+json'}
     base='https://github.com/indramontesmx/SafeTube-Updates/releases/'
     candidates=[]
     if self.d['settings'].get('include_prereleases',False):
      req=urllib.request.Request('https://api.github.com/repos/indramontesmx/SafeTube-Updates/releases?per_page=100',headers=headers)
      with urllib.request.urlopen(req,timeout=15) as r: releases=json.loads(r.read(8000000))
      for release in releases:
       tag=release.get('tag_name','')
       if release.get('draft') or not re.fullmatch(r'windows-v[0-9]+[.][0-9]+[.][0-9]+',tag):continue
       names={asset.get('name') for asset in release.get('assets',[])}
       if 'windows-update.json' in names and 'SafeTube-Setup-'+tag[9:]+'-x64.exe' in names:
        candidates.append((tuple(map(int,tag[9:].split('.'))),tag,bool(release.get('prerelease'))))
     if candidates:
      version,tag,pre=max(candidates)
      url=base+'download/'+tag+'/windows-update.json'
     else:
      tag=None; pre=False; url=base+'latest/download/windows-update.json'
     req=urllib.request.Request(url,headers=headers)
     with urllib.request.urlopen(req,timeout=15) as r: m=json.loads(r.read(65536))
     if not re.fullmatch(r'[0-9]+[.][0-9]+[.][0-9]+',m['version']) or not re.fullmatch(r'[a-f0-9]{64}',m['sha256']) or (tag and tag!='windows-v'+m['version']):raise ValueError('Invalid update manifest')
     m['prerelease']=pre
     self.update_queue.put(('checked',(m,automatic))); return
    try:
     req=urllib.request.Request('https://api.github.com/repos/indramontesmx/SafeTube-Updates/contents/latest.json?ref=main'""")
replace("  if getattr(sys,'frozen',False):self.update_message('Automatic updates require the Python launcher installation.'); return\n","")
replace("    with urllib.request.urlopen(UPDATE_ROOT+'versions/'", """    if getattr(sys,'frozen',False):
     url='https://github.com/indramontesmx/SafeTube-Updates/releases/download/windows-v'+m['version']+'/SafeTube-Setup-'+m['version']+'-x64.exe'
     with urllib.request.urlopen(url,timeout=60) as r: data=self.read_update_download(r,200000000)
     if len(data)>200000000 or hashlib.sha256(data).hexdigest()!=m['sha256']:raise ValueError('Installer checksum mismatch')
     self.update_queue.put(('downloaded',(m,data))); return
    with urllib.request.urlopen(UPDATE_ROOT+'versions/'""")
replace("  m,data=value; target=BASE/'SafeTube.py';", """  if getattr(sys,'frozen',False):
   m,data=value
   try:
    self.save()
    folder=Path(tempfile.mkdtemp(prefix='SafeTube-update-')); installer=folder/'SafeTube-Setup.exe'; installer.write_bytes(data)
    env=os.environ.copy(); env['PYINSTALLER_RESET_ENVIRONMENT']='1'
    for key in list(env):
     if key.startswith('_PYI_') or key=='_MEIPASS2':env.pop(key,None)
    subprocess.Popen([str(installer),'/VERYSILENT','/SUPPRESSMSGBOXES','/NORESTART','/CLOSEAPPLICATIONS','/DIR='+str(Path(sys.executable).parent),'/UPDATE','/LOG='+str(folder/'install.log')],cwd=str(folder),env=env)
   except Exception as e:self.update_message('Installation failed: '+str(e)); return
   self.close(); return
  m,data=value; target=BASE/'SafeTube.py';""")
p.write_text(s,encoding='utf-8')
