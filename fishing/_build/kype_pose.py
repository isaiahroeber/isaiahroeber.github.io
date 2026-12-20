import cv2, numpy as np, sys
src=cv2.imread('fish_clean.png',cv2.IMREAD_UNCHANGED).astype(np.float32)
h,w=src.shape[:2]; P=int(.22*h)
src=cv2.copyMakeBorder(src,P,P,40,40,cv2.BORDER_CONSTANT,value=(0,0,0,0)); H,W=src.shape[:2]
def pose(A_arch,A_tail,tilt,name,taper=.0):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    u=(xx-40)/w                                  # 0 nose .. 1 tail tip
    # S-curve: nose up, slight sag behind the head, tail kicked up and swept
    dy=(-A_arch*np.sin(np.pi*np.clip(u,0,1))      # arch the back
        -A_tail*np.clip((u-.62)/.38,0,1)**2*h      # tail kick
        +tilt*(u-.5)*h)                          # whole-body tilt (nose up when tilt>0)
    dy=dy*1.0
    # slight perspective: tail end a touch shorter (turning away)
    cy=H/2+dy
    sy=1+taper*np.clip((u-.55)/.45,0,1)
    mapy=cy+(yy-cy)*sy - dy
    out=cv2.remap(src,xx,mapy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    a=out[...,3]; ys,xs=np.where(a>10); out=out[ys.min()-6:ys.max()+7,xs.min()-6:xs.max()+7]
    cv2.imwrite(f'pose_{name}.png',out.clip(0,255).astype(np.uint8))
    bg=np.zeros((out.shape[0]+160,out.shape[1]+160,3),np.float32); bg[:]=(99,61,28)
    al=out[...,3:]/255; bg[80:-80,80:-80]=out[...,:3]*al+bg[80:-80,80:-80]*(1-al)
    cv2.imwrite(f'prevpose_{name}.png',cv2.resize(bg.clip(0,255).astype(np.uint8),None,fx=.27,fy=.27,interpolation=cv2.INTER_AREA))
# arch in px (2x coords), tail kick as fraction of height, tilt fraction
pose(60,.16,.10,'a')
pose(35,.24,.14,'b',taper=.12)

def spline_pose(us,ups,name,taper=0.):
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    u=np.clip((xx[0]-40)/w,0,1)
    from numpy import interp
    # smooth via cubic through points
    import numpy.polynomial.polynomial as P_
    c=np.polyfit(us,ups,4); d=np.polyval(c,u)*h      # upward displacement per column
    dy=-d[None,:].repeat(H,0)
    cy=H/2+dy; sy=1+taper*np.clip((u-.55)/.45,0,1)[None,:]
    mapy=cy+(yy-cy)*sy-dy
    out=cv2.remap(src,xx,mapy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    a=out[...,3]; ys,xs=np.where(a>10); out=out[ys.min()-6:ys.max()+7,xs.min()-6:xs.max()+7]
    cv2.imwrite(f'pose_{name}.png',out.clip(0,255).astype(np.uint8))
    bg=np.zeros((out.shape[0]+160,out.shape[1]+160,3),np.float32); bg[:]=(99,61,28)
    al=out[...,3:]/255; bg[80:-80,80:-80]=out[...,:3]*al+bg[80:-80,80:-80]*(1-al)
    cv2.imwrite(f'prevpose_{name}.png',cv2.resize(bg.clip(0,255).astype(np.uint8),None,fx=.27,fy=.27,interpolation=cv2.INTER_AREA))
spline_pose([0,.3,.6,.85,1],[.13,.02,-.05,.05,.22],'c',taper=.10)
spline_pose([0,.3,.55,.8,1],[-.04,.05,.04,-.04,-.16],'d',taper=.10)
spline_pose([0,.25,.5,.75,1],[-.10,.07,.07,-.07,-.30],'e',taper=.16)
spline_pose([0,.25,.5,.75,1],[-.15,.10,.10,-.10,-.40],'f',taper=.22)
