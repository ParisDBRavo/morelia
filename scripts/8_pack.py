# Packs terrain and models as gzipped base64 text (docs/pack/*.json) and stores model vertices as 16-bit integers.
import base64,json,glob,os,gzip,struct,re
import numpy as np
def quant(b):
    n=struct.unpack('<I',b[12:16])[0];j=json.loads(b[20:20+n]);B=b[28+n:];A,V=j['accessors'],j['bufferViews'];out=bytearray();nv=[];na=[]
    T={5126:('<f4',4),5123:('<u2',2),5125:('<u4',4),5121:('u1',1)};N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
    def get(i):
        a=A[i];v=V[a['bufferView']];t,s=T[a['componentType']];k=N[a['type']];assert 'byteStride' not in v or v['byteStride']==s*k;o=v.get('byteOffset',0)+a.get('byteOffset',0);x=np.frombuffer(B,t,a['count']*k,o);return x.reshape(-1,k) if k>1 else x
    def put(x,ct,ty,target,norm=False,**e):
        while len(out)%4: out.append(0)
        d=x.tobytes();v={'buffer':0,'byteOffset':len(out),'byteLength':len(d),'target':target}
        if target==34962: v['byteStride']=x.shape[1]*x.itemsize
        nv.append(v);out.extend(d);a={'bufferView':len(nv)-1,'componentType':ct,'count':len(x),'type':ty,**e}
        if norm:a['normalized']=True
        na.append(a);return len(na)-1
    own={nd['mesh']:nd for nd in j['nodes'] if 'mesh' in nd};err=0
    for mi,m in enumerate(j['meshes']):
        nd=own[mi];assert not any(k in nd for k in('scale','rotation','translation','matrix','children'))
        P=[get(p['attributes']['POSITION']) for p in m['primitives']];lo=np.min([p.min(0) for p in P],0);hi=np.max([p.max(0) for p in P],0);c=(lo+hi)/2;s=float((hi-lo).max()/2) or 1.
        for p,x in zip(m['primitives'],P):
            q=np.round((x-c)/s*32767).astype('<i2');err=max(err,float(np.abs(q/32767*s+c-x).max()));at=p['attributes'];r={}
            r['POSITION']=put(np.pad(q,((0,0),(0,1))),5122,'VEC3',34962,True,min=(q.min(0)/1).astype(int).tolist(),max=q.max(0).astype(int).tolist())
            r['NORMAL']=put(np.pad(np.round(get(at['NORMAL'])*127).astype('i1'),((0,0),(0,1))),5120,'VEC3',34962,True)
            if 'COLOR_0' in at: r['COLOR_0']=put(np.round(get(at['COLOR_0'])/257).astype('u1'),5121,'VEC4',34962,True)
            i=get(p['indices']);u=i.max()>65534;p['indices']=put(i.astype('<u4' if u else '<u2'),5125 if u else 5123,'SCALAR',34963);p['attributes']=r
        nd['translation']=[float(v) for v in c];nd['scale']=[s]*3
    while len(out)%4: out.append(0)
    j['accessors'],j['bufferViews'],j['buffers']=na,nv,[{'byteLength':len(out)}];j['extensionsUsed']=sorted(set(j.get('extensionsUsed',[]))|{'KHR_mesh_quantization'});j['extensionsRequired']=sorted(set(j.get('extensionsRequired',[]))|{'KHR_mesh_quantization'})
    J=json.dumps(j,separators=(',',':')).encode();J+=b' '*(-len(J)%4);return struct.pack('<4sII',b'glTF',2,28+len(J)+len(out))+struct.pack('<II',len(J),0x4E4F534A)+J+struct.pack('<II',len(out),0x4E4942)+bytes(out),err
os.makedirs('docs/pack',exist_ok=True)
N=49152;worst=0
for f in glob.glob('data/bin/*.bin')+glob.glob('models/*.glb'):
    b=open(f,'rb').read()
    if f.endswith('.glb'): b,e=quant(b);worst=max(worst,e)
    b=gzip.compress(b,9,mtime=0);n=os.path.basename(f).split('.')[0]
    L=[base64.b64encode(b[i:i+N]).decode() for i in range(0,len(b),N)]
    open(f'docs/pack/{n}.json','w',newline='\n').write('[\n'+',\n'.join(json.dumps(x) for x in L)+'\n]')
t=sum(os.path.getsize(f) for f in glob.glob('docs/pack/*')+['docs/data/city.json','docs/data/ground.jpg','docs/data/centro.jpg','docs/data/zoo.jpg','docs/data/campus.jpg','docs/data/panteon.jpg'])
s=open('docs/app.js',encoding='utf8').read();s,k=re.subn(r'TOTAL = \d+',f'TOTAL = {t}',s);assert k==1;open('docs/app.js','w',encoding='utf8',newline='\n').write(s)
print('largest rounding %.2f mm'%(worst*1000),'| pack+data MB',round(t/1e6,2),'| catedral MB',os.path.getsize('docs/pack/catedral.json')/1e6)
