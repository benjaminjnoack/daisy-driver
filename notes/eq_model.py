"""Magnitude model of the firmware's EQ filters, for comparing with
`scope.py response` captures (notes/eq-profile.md).

Formulas: DaisySP 599511b DaisySP-LGPL/Source/Filters/atone.cpp and
tone.cpp (Csound atone/tone: y = c2*(y1 - x1 + x) and y = (1-c2)*x + c2*y1,
b = 2 - cos(2*pi*f/sr), c2 = b - sqrt(b^2 - 1)); the mid peaking filter is
PeakingEq in effect.cpp (RBJ Audio EQ Cookbook). Sample rate 48 kHz (libDaisy
src/daisy_seed.cpp:258, SAI_48KHZ). Knob mappings as in effect.cpp.
"""
import numpy as np, csv
SR=48000.0
def z(f): return np.exp(-2j*np.pi*np.asarray(f)/SR)
def c2_of(fc):
    b=2-np.cos(2*np.pi*fc/SR); return b-np.sqrt(b*b-1)
def atone(f,fc):  # DaisySP ATone: y = c2*(y1 - x1 + x)
    c2=c2_of(fc); zz=z(f); return c2*(1-zz)/(1-c2*zz)
def tone(f,fc):   # DaisySP Tone: y = c1*x + c2*y1, c1=1-c2
    c2=c2_of(fc); zz=z(f); return (1-c2)/(1-c2*zz)
def peq(f,f0,q,gdb):
    A=10**(gdb/40); w0=2*np.pi*f0/SR; al=np.sin(w0)/(2*q); cw=np.cos(w0)
    b=[1+al*A,-2*cw,1-al*A]; a=[1+al/A,-2*cw,1-al/A]; zz=z(f)
    return (b[0]+b[1]*zz+b[2]*zz**2)/(a[0]+a[1]*zz+a[2]*zz**2)
def kf(k,lo,hi): return lo*(hi/lo)**k
def model_db(f,tight,tone_k,mid_k,midf,q=0.7):
    H=atone(f,kf(tight,20,800))*tone(f,kf(tone_k,800,12000))*peq(f,midf,q,(mid_k-0.5)*24)
    return 20*np.log10(np.abs(H))
def load(path):
    rows=list(csv.reader(open(path))); hdr=rows[0]; d=np.array([[float(x) for x in r] for r in rows[1:]])
    return hdr,d
def corner(f,h,level=-3,side='high'):
    # h normalised; find where it crosses level
    idx=np.where(h>=level)[0]
    if side=='high':  # highpass: first freq where h >= level
        i=idx[0]; 
        if i==0: return f[0]
        return np.exp(np.interp(level,[h[i-1],h[i]],[np.log(f[i-1]),np.log(f[i])]))
    else:
        i=idx[-1]
        if i==len(h)-1: return f[-1]
        return np.exp(np.interp(level,[h[i+1],h[i]],[np.log(f[i+1]),np.log(f[i])]))
