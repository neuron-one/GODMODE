"""desk.py : hands for Windows programs that have no commands, on top of Cua Driver 0.88.0 (MIT, github.com/trycua/cua).
python desk.py start | stop | windows [word]
python desk.py open <aumid or full path to .exe>
python desk.py see <window_id> [shot.png] [word]     controls of the window as text (rows with [N]), optional picture
python desk.py press <window_id> <automation id or exact name>      background, the window stays where it is
python desk.py type <window_id> <automation id or exact name> <text>
python desk.py key <window_id> <key>
python desk.py drag <window_id> "x,y x,y ..." [front]               points of the picture from `see`; front = the window comes forward for a moment
Every action prints what the window shows afterwards only through `see`: "Sent" is not proof, look again.
"""
import json,os,re,subprocess,sys,time
D=os.path.dirname(os.path.abspath(__file__)); E=os.environ.get('CUA_DRIVER') or os.path.join(D,'bin','cua-driver.exe'); ENV={**os.environ,'DO_NOT_TRACK':'1','CUA_TELEMETRY':'0','CUA_DRIVER_RS_TELEMETRY_ENABLED':'false'}; SES='desk'
def run(*a,**k): return subprocess.run([E,*a],capture_output=True,text=True,encoding='utf-8',env=ENV,**k)
def call(tool,args,*x,text=True):
    r=run('call',*x,*(['--text'] if text else []),tool,json.dumps(args))
    if r.returncode: sys.exit('refused: '+(r.stderr or r.stdout).strip()[:600])
    return r.stdout
def alive(): return 'daemon is running' in run('status').stdout
def start():
    if alive(): return print('already running')
    subprocess.Popen([E,'serve'],env=ENV,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,creationflags=0x08000000)
    for _ in range(40):
        if alive(): return print('running')
        time.sleep(.25)
    sys.exit('did not start')
def windows(): return json.loads(call('list_windows',{},text=False))['windows']
def target(i):
    w=[w for w in windows() if w['window_id']==int(i)]
    if not w: sys.exit('no such window')
    return dict(pid=w[0]['pid'],window_id=w[0]['window_id'],session=SES)
def see(g,shot=None,word=None):
    a={**g,'include_screenshot':bool(shot)}
    if word: a['query']=word
    return call('get_window_state',a,*(['--screenshot-out-file',os.path.abspath(shot)] if shot else []))
def token(g,name):
    s=see(g); snap=re.search(r'snapshot_id=(s[0-9a-f]{8})',s).group(1); esc=re.escape(name); hit=[re.search(r'\[(\d+)\]',l).group(1) for l in s.splitlines() if re.search(r'^\s*- \[\d+\]',l) and re.search(rf'(\bid={esc}(?=[ \]])|^\s*- \[\d+\] \w+ "{esc}")',l)]
    if len(hit)!=1: sys.exit(f'{len(hit)} controls named {name}, need exactly one')
    return f'{snap}:{hit[0]}'
def main(a):
    c=a[0] if a else ''
    if c and not os.path.isfile(E): sys.exit('cua-driver.exe not found: see "Install once" in SKILL.md')
    if c=='start': return start()
    if c=='stop': return print(run('stop').stdout.strip() or 'stopped')
    if not alive(): sys.exit('not running: desk.py start')
    if c=='windows':
        for w in windows():
            if len(a)<2 or a[1].lower() in (w['title']+w['app_name']).lower(): print(w['window_id'],w['app_name'],'|',w['title'])
    elif c=='open': o=json.loads(call('launch_app',{'aumid':a[1]} if '!' in a[1] else {'path':a[1]},text=False)); print([(w['window_id'],w['title']) for w in o['windows']])
    elif c=='see': print(see(target(a[1]),next((x for x in a[2:] if x.endswith('.png')),None),next((x for x in a[2:] if not x.endswith('.png')),None)))
    elif c=='press': g=target(a[1]); print(call('click',{**g,'element_token':token(g,a[2])}).strip())
    elif c=='type': g=target(a[1]); print(call('type_text',{**g,'element_token':token(g,a[2]),'text':a[3]}).strip())
    elif c=='key': print(call('press_key',{**target(a[1]),'key':a[2]}).strip())
    elif c=='drag': print(call('drag',{**target(a[1]),'path':[[float(v) for v in p.split(',')] for p in a[2].split()],'duration_ms':900,**({'delivery_mode':'foreground'} if 'front' in a[3:] else {})}).strip())
    else: print(__doc__)
main(sys.argv[1:])
