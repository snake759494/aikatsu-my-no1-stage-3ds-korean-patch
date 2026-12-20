import os
n=0
for r,_,fs in os.walk('romfs'):
    t='_rb/'+r; os.makedirs(t,exist_ok=True)
    for f in fs:
        a=os.path.join(r,f); o=os.path.join('out_romfs'+r[5:],f); src=o if os.path.exists(o) else a; d=os.path.join(t,f)
        if os.path.exists(d):
            if os.path.samefile(d,src): continue
            os.remove(d)
        os.link(src,d); n+=1
print('sync',n)
