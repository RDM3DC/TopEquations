import ctypes as C, ctypes.util, io, json, struct, time, zipfile, hashlib, platform
from pathlib import Path
import numpy as np
import cadquery as cq
Z=C.CDLL(ctypes.util.find_library('zstd'))
for name, args, ret in [('ZSTD_compressBound',[C.c_size_t],C.c_size_t),('ZSTD_compress',[C.c_void_p,C.c_size_t,C.c_void_p,C.c_size_t,C.c_int],C.c_size_t),('ZSTD_decompress',[C.c_void_p,C.c_size_t,C.c_void_p,C.c_size_t],C.c_size_t),('ZSTD_isError',[C.c_size_t],C.c_uint),('ZSTD_versionString',[],C.c_char_p)]:
 f=getattr(Z,name);f.argtypes=args;f.restype=ret

def zc(b):
 out=C.create_string_buffer(Z.ZSTD_compressBound(len(b))); n=Z.ZSTD_compress(out,len(out),b,len(b),3);assert not Z.ZSTD_isError(n);return out.raw[:n]
def zd(b,n):
 out=C.create_string_buffer(n); k=Z.ZSTD_decompress(out,n,b,len(b));assert not Z.ZSTD_isError(k) and k==n;return out.raw[:k]
def xor(a,b):return np.bitwise_xor(np.frombuffer(a,dtype='u1'),np.frombuffer(b,dtype='u1')).tobytes()
def pack(v,f):return struct.pack('<II',len(v),len(f))+v.astype('<f4').tobytes()+f.astype('<u4').tobytes()
def unpack(b):
 n,m=struct.unpack_from('<II',b);return np.frombuffer(b,'<f4',3*n,8).reshape(-1,3),np.frombuffer(b,'<u4',3*m,8+12*n).reshape(-1,3)
# Four proper rotations about Z, exact signed permutations, and float32 translation.
def rot(v,k):
 x,y,z=v.T;return np.column_stack([(x,y,-x,-y)[k],(y,-x,-y,x)[k],z]).astype('<f4')
def predict(b,k,t):
 v,f=unpack(b);return pack(rot(v,k)+t,f)
def discover(a,b):
 av,af=unpack(a);bv,bf=unpack(b)
 if av.shape!=bv.shape or not np.array_equal(af,bf):return None
 # Fixed sample, robust translation via componentwise median; no oracle access.
 ix=np.linspace(0,len(av)-1,min(64,len(av)),dtype=int);best=None
 for k in range(4):
  r=rot(av[ix],k);t=np.median(bv[ix]-r,axis=0).astype('<f4');score=int(np.count_nonzero((r+t).view('u4')!=bv[ix].view('u4')))
  if best is None or score<best[0]:best=(score,k,t)
 return best[1:]

def stream_pack(frames):return b''.join(struct.pack('<I',len(b))+b for b in frames)
def stream_unpack(b):
 out=[];p=0
 while p<len(b):n=struct.unpack_from('<I',b,p)[0];p+=4;out.append(b[p:p+n]);p+=n
 assert p==len(b);return out

def encode(frames,mode):
 if mode=='zip':
  s=io.BytesIO()
  with zipfile.ZipFile(s,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:z.writestr('frames.bin',stream_pack(frames))
  return s.getvalue(),0,{}
 if mode=='zstd_stream':
  raw=stream_pack(frames);return struct.pack('<I',len(raw))+zc(raw),0,{}
 records=[];discovery=0;counts={};prev=None
 for b in frames:
  opts=[(b'R',zc(b))]
  if prev is not None and len(prev)==len(b) and mode!='zstd_frames':opts.append((b'D',zc(xor(prev,b))))
  if prev is not None and mode=='transform':
   start=time.perf_counter_ns();p=discover(prev,b);discovery+=time.perf_counter_ns()-start
   if p is not None:
    k,t=p;opts.append((b'T'+bytes([k])+t.tobytes(),zc(xor(predict(prev,k,t),b))))
  h,payload=min(opts,key=lambda x:len(x[0])+len(x[1]));counts[h[:1].decode()]=counts.get(h[:1].decode(),0)+1
  records.append(struct.pack('<II',len(b),len(h)+len(payload))+h+payload);prev=b
 return b''.join(records),discovery,counts

def decode(data,mode):
 if mode=='zip':
  with zipfile.ZipFile(io.BytesIO(data)) as z:return stream_unpack(z.read('frames.bin'))
 if mode=='zstd_stream':return stream_unpack(zd(data[4:],struct.unpack_from('<I',data)[0]))
 p=0;out=[]
 while p<len(data):
  n,l=struct.unpack_from('<II',data,p);p+=8;rec=data[p:p+l];p+=l;kind=rec[:1]
  if kind==b'R':b=zd(rec[1:],n)
  elif kind==b'D':b=xor(out[-1],zd(rec[1:],n))
  elif kind==b'T':b=xor(predict(out[-1],rec[1],np.frombuffer(rec,'<f4',3,2)),zd(rec[14:],n))
  else:raise ValueError(kind)
  out.append(b)
 assert p==len(data);return out

def cad_models():
 flange=cq.Workplane('XY').circle(40).circle(16).extrude(10).faces('>Z').workplane().polarArray(30,0,360,8).hole(5)
 bracket=cq.Workplane('XY').box(65,40,10).faces('>Z').workplane().pushPoints([(-22,-12),(22,-12),(-22,12),(22,12)]).hole(6).faces('>Z').workplane().rect(15,25).extrude(24)
 pulley=cq.Workplane('XY').circle(32).circle(8).extrude(25).faces('>Z').workplane().circle(27).circle(21).cutBlind(-5).faces('<Z').workplane().circle(27).circle(21).cutBlind(-5)
 return {'flange':flange,'bracket':bracket,'pulley':pulley}
def mesh(obj,tol=.08,ang=.15):
 v,f=obj.val().tessellate(tol,ang);return np.array([p.toTuple() for p in v],dtype='<f4'),np.array(f,dtype='<u4')
def main():
 rows=[];models={};rng=np.random.default_rng(20261212);modes=['zip','zstd_stream','zstd_frames','delta','transform'];checks=0
 fresh=cad_models()
 for name,obj in cad_models().items():
  v,f=mesh(obj);alt=mesh(fresh[name],.015,.04);assert len(alt[0])!=len(v);base=pack(v,f);models[name]={'vertices':len(v),'triangles':len(f),'fine_vertices':len(alt[0]),'fine_triangles':len(alt[1]),'sha256':hashlib.sha256(base).hexdigest(),'solid_valid':bool(obj.val().isValid())};assert models[name]['solid_valid']
  for regime in ['rigid','local_edit','reordered_remesh']:
   frames=[base];a=v.copy();faces=f.copy()
   for i in range(1,9):
    if regime=='reordered_remesh' and i==4:a,faces=(x.copy() for x in alt)
    a=rot(a,1+i%3)+np.array([i*.25,-i*.5,1],dtype='<f4')
    if regime=='local_edit':
     ix=rng.choice(len(a),max(1,len(a)//100),replace=False);a[ix,2]+=np.float32(.125)
    if regime=='reordered_remesh':
     perm=rng.permutation(len(a));inv=np.argsort(perm);a=a[perm];faces=inv[faces].astype('<u4')
    frames.append(pack(a,faces))
   row={'model':name,'regime':regime,'raw_bytes':len(stream_pack(frames)),'frames':len(frames),'codecs':{}}
   for mode in modes:
    et=[];dt=[];disc=[]
    for _ in range(3):
     t=time.perf_counter_ns();data,d,c=encode(frames,mode);et.append(time.perf_counter_ns()-t);disc.append(d)
     t=time.perf_counter_ns();out=decode(data,mode);dt.append(time.perf_counter_ns()-t);assert out==frames;checks+=len(frames)
    row['codecs'][mode]={'bytes':len(data),'encode_ms':round(float(np.median(et))/1e6,4),'decode_ms':round(float(np.median(dt))/1e6,4),'discovery_ms':round(float(np.median(disc))/1e6,4),'modes':c}
   rows.append(row)
 totals={m:{key:round(sum(r['codecs'][m][key] for r in rows),4) for key in ['bytes','encode_ms','decode_ms','discovery_ms']} for m in modes}
 result={'environment':{'python':platform.python_version(),'numpy':np.__version__,'cadquery':cq.__version__,'zstd':Z.ZSTD_versionString().decode()},'models':models,'exact_frame_checks':checks,'raw_bytes':sum(r['raw_bytes'] for r in rows),'totals':totals,'rows':rows}
 print(json.dumps(result,indent=2));Path(__file__).with_name('results.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
