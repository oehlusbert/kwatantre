from PIL import Image,ImageDraw
def draw(o,size=1000,lw=None,bg='white',ink='black',core=None,ss=2):
    Z=size*ss;e=o['extent'];k=Z/2/e;lw=lw or max(1.5,.085*o['cell']*k);im=Image.new('RGB',(Z,Z),bg);d=ImageDraw.Draw(im);P=lambda q:(Z/2+q[0]*k,Z/2+q[1]*k)
    for p in o['prims']:
        c=(core or ink) if p.get('core') else ink
        if 'p' in p:
            w=max(1,round(lw*p.get('w',1)));q=[P(x) for x in p['p']];d.line(q,fill=c,width=w,joint='curve')
            for x in(q[0],q[-1]): d.ellipse([x[0]-w/2,x[1]-w/2,x[0]+w/2,x[1]+w/2],fill=c)
        else: x,y=P(p['d']);r=p['d'][2]*k;d.ellipse([x-r,y-r,x+r,y+r],fill=c)
    return im.resize((size,size),Image.LANCZOS)
