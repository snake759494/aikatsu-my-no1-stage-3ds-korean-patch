"""RPC 입력: python scripts/go.py 이름 a b up*3 t:160,120 w1.5 h:a(길게)   -> 마지막에 _view/이름.png"""
import sys,time,os;sys.path.insert(0,os.path.dirname(__file__));from rpc import R
r=R(); V=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'_view')
def press(**kw):
    for _ in range(3):
        try: r.set_input(**kw); return
        except Exception: time.sleep(0.2)
def shot(n):
    for _ in range(3):
        try: r.save_screenshot(os.path.join(V,n+'.png')); return
        except Exception: time.sleep(0.3)
import emu
def dlg():
    if any(t in('Azahar','소프트웨어 키보드') for h,p,t in emu.windows()): print('★키보드/대화창 열림'); sys.exit(0)
for c in sys.argv[2:]:
    dlg()
    if c.startswith('w'): time.sleep(float(c[1:])); continue
    if c.startswith('c:'):
        q,_,d=c[2:].partition('@'); press(circle_pad=tuple(map(int,q.split(',')))); time.sleep(float(d or .3)); press(); time.sleep(.3); continue
    if c.startswith('S:'): r.save_state(int(c[2:])); continue
    if c.startswith('L:'): r.load_state(int(c[2:])); time.sleep(1); continue
    if c.startswith('s:'): shot(c[2:]); continue
    k,_,n=c.partition('*'); k,_,wt=k.partition('@')
    for i in range(int(n or 1)):
        if k.startswith('t:'): press(touch=tuple(map(int,k[2:].split(','))))
        elif k.startswith('h:'): press(buttons=(k[2:],)); time.sleep(1.0)
        else: press(buttons=tuple(k.split('+')))
        time.sleep(0.12); press(); time.sleep(float(wt) if wt else 0.35)
time.sleep(.2);dlg();shot(sys.argv[1])
