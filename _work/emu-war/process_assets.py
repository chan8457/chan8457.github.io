# 초록(스프라이트)·검정(효과) 시트 → 투명 PNG 개별 스프라이트
# 사용: python3 process_assets.py <raw 폴더> <sprites 출력 폴더>
import sys, numpy as np
from PIL import Image
from pathlib import Path
RAW=Path(sys.argv[1]); OUT=Path(sys.argv[2]); OUT.mkdir(parents=True,exist_ok=True)
SHEETS={
 'S01_emu_run_green.png':['emu_run1','emu_run2','emu_run3','emu_run4'],
 'S02_emu_poses_green.png':['emu_curious','emu_peck','emu_smug','emu_medal'],
 'S03_meredith_green.png':['mer_salute','mer_bino','mer_shock','mer_sigh'],
 'S04_gunners_green.png':['gun_aim','gun_jam','gun_walk'],
 'S05_truck_green.png':['truck1','truck2'],
 'S06_farmers_green.png':['farmer_angry','farmer_despair','farmers_plead'],
 'S07_pearce_green.png':['pearce_desk'],
 'S08_fence_green.png':['fence_ok','fence_broken'],
 'FX_dust.png':['fx_dust1','fx_dust2','fx_dust3','fx_dust4'],
 'FX_puff.png':['fx_puff1','fx_puff2','fx_puff3'],
 'FX_steam.png':['fx_steam'],
}
def key_green(im):
    a=np.asarray(im.convert('RGB')).astype(np.float32)/255
    r,g,b=a[...,0],a[...,1],a[...,2]
    d=g-np.maximum(r,b)                       # 초록 우세 정도
    alpha=1-np.clip((d-0.12)/0.25,0,1)        # 0.12 이하=불투명, 0.37 이상=투명
    # 디스필: 초록을 r,b 최대값으로 제한
    g2=np.minimum(g,np.maximum(r,b)*1.02)
    rgb=np.stack([r,g2,b],-1)
    # 가장자리 1px 축소(초록 번짐 제거)
    p=np.pad(alpha,1,mode='edge')
    alpha=np.min(np.stack([p[i:i+alpha.shape[0],j:j+alpha.shape[1]] for i in range(3) for j in range(3)]),0)
    return rgb,alpha
def key_black(im):
    a=np.asarray(im.convert('RGB')).astype(np.float32)/255
    lum=a.max(-1)
    alpha=np.clip((lum-0.06)/0.6,0,1)
    rgb=np.clip(a/np.maximum(alpha[...,None],1e-3),0,1)  # 미리 곱해진 색 복원
    return rgb,alpha
def drop_small_blobs(a2,ratio=0.15,ds=4):
    # 연결 요소(4방향) 라벨링: 축소 마스크에서 BFS, 가장 큰 덩어리의 ratio 미만 조각 제거
    from collections import deque
    H,W=a2.shape; h,w=(H+ds-1)//ds,(W+ds-1)//ds
    pad=np.zeros((h*ds,w*ds),bool); pad[:H,:W]=a2>0.3
    m=pad.reshape(h,ds,w,ds).any((1,3))
    lab=np.zeros((h,w),np.int32); sizes=[0]; k=0
    for y0,x0 in zip(*np.nonzero(m)):
        if lab[y0,x0]: continue
        k+=1; lab[y0,x0]=k; q=deque([(y0,x0)]); c=0
        while q:
            y,x=q.popleft(); c+=1
            for yy,xx in ((y+1,x),(y-1,x),(y,x+1),(y,x-1)):
                if 0<=yy<h and 0<=xx<w and m[yy,xx] and not lab[yy,xx]: lab[yy,xx]=k; q.append((yy,xx))
        sizes.append(c)
    if k<=1: return a2
    big=max(sizes); keep=np.array([s>=ratio*big for s in sizes]); keep[0]=False
    full=np.repeat(np.repeat(keep[lab],ds,0),ds,1)[:H,:W]
    return a2*full
def split(alpha,n):
    if n==1:
        cols=np.where((alpha>0.3).sum(0)>2)[0]; return [(cols.min(),cols.max()+1)]
    occ=(alpha>0.3).sum(0)>2
    runs=[];s=None
    for x,v in enumerate(occ):
        if v and s is None: s=x
        if not v and s is not None: runs.append([s,x]); s=None
    if s is not None: runs.append([s,len(occ)])
    # 작은 틈(20px 미만) 합치기
    m=[]
    for r in runs:
        if m and r[0]-m[-1][1]<20: m[-1][1]=r[1]
        else: m.append(r)
    m=[r for r in m if r[1]-r[0]>25]
    while len(m)>n:   # 가장 좁은 틈 합치기
        gaps=[m[i+1][0]-m[i][1] for i in range(len(m)-1)]; i=int(np.argmin(gaps)); m[i][1]=m[i+1][1]; del m[i+1]
    if len(m)<n:
        W=alpha.shape[1]; print('  ! 분리 실패, 균등 분할'); m=[[int(W*i/n),int(W*(i+1)/n)] for i in range(n)]
    return [tuple(r) for r in m]
for fn,names in SHEETS.items():
    p=RAW/fn
    if not p.exists(): print('없음',fn); continue
    im=Image.open(p)
    rgb,alpha=(key_black(im) if fn.startswith('FX') else key_green(im))
    parts=split(alpha,len(names))
    rows=np.where((alpha>0.3).sum(1)>2)[0]; top,bot=rows.min(),rows.max()+1   # 시트 공통 세로 범위(크기 비율 유지)
    for (x0,x1),nm in zip(parts,names):
        sub_a=alpha[:,x0:x1]; r2=np.where((sub_a>0.3).sum(1)>1)[0]
        shared=fn.startswith(('S01','S05'))   # 달리기·트럭 프레임은 세로 범위 공통(프레임 간 크기 고정)
        t,b=((top,bot) if shared else (r2.min(),r2.max()+1))
        pad=6; x0p=max(0,x0-pad); x1p=min(alpha.shape[1],x1+pad); t=max(0,t-pad); b=min(alpha.shape[0],b+pad)
        a2=alpha[t:b,x0p:x1p].copy()
        occ=(a2>0.3).sum(0)>0; runs=[];st=None
        for x,v in enumerate(occ):
            if v and st is None: st=x
            if not v and st is not None: runs.append([st,x]); st=None
        if st is not None: runs.append([st,len(occ)])
        if len(runs)>1:   # 옆 그림 조각(가장자리 작은 덩어리) 제거: 가장 넓은 덩어리만 남김
            big=max(runs,key=lambda r:r[1]-r[0])
            for r in runs:
                if r is not big and (r[1]-r[0])<0.25*(big[1]-big[0]): a2[:,r[0]:r[1]]=0
        if fn.startswith('S01'): a2=drop_small_blobs(a2)   # 달리기 시트의 옆 프레임 발가락 조각 제거
        out=np.dstack([rgb[t:b,x0p:x1p],a2])
        # 같은 시트 안 다른 그림 조각 제거: 이 칸 밖은 이미 잘렸음
        Image.fromarray((out*255).astype(np.uint8),'RGBA').save(OUT/f'{nm}.png')
        print(f'{nm}: {x1p-x0p}x{b-t}')
