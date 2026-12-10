"""Exact finite spot checks. These are error traps, not proof certificates."""
from fractions import Fraction as Q
from math import comb
from pathlib import Path
import json

results={}
# The coupon representation: compute the death-chain law exactly, independently
# of the indicator-moment formula. Theta here ranges over admissible examples.
for R in (4,5,8,12):
    for theta in (Q(1,6*R),Q(1,12*R)):
        u=3*theta
        law=[Q(0)]*(R+1)
        law[R]=Q(1)
        for steps in range(21):
            m=sum(n*p for n,p in enumerate(law))
            second=sum(n*n*p for n,p in enumerate(law))
            assert m==R*(1-u)**steps
            assert second==m+R*(R-1)*(1-2*u)**steps
            assert second<=m*m+m
            detection=sum((1-Q(1,2**n))*p for n,p in enumerate(law))
            assert detection>=m/(m+2)
            nxt=[Q(0)]*(R+1)
            for n,p in enumerate(law):
                nxt[n]+=p*(1-n*u)
                if n: nxt[n-1]+=p*n*u
            law=nxt
results['coupon_chain_exact_moments']='PASS: 168 rank/time examples'
# Field bounds reduced to elementary inequalities, with exact integers.
for R in range(4,2001):
    H=sum((Q(1,j) for j in range(1,R+1)),Q(0))
    assert 8*H*(6*R+3)<=2**(3*R)
    assert 8*H<=2**(6*R*R+7*R)
results['explicit_field_inequalities']='PASS: R=4,...,2000 (proof covers all R)'
# Independently enumerate single-block slope laws over additive binary groups.
# All arithmetic is exact; tensor chi-squared identity is separately expanded.
for n in (2,4,8):
    uniform=Q(1,n*n)
    singleton={(x,y):Q(0) for x in range(n) for y in range(n)}
    for v in range(n):
        for pair in ((v,0),(0,v),(v,v)):
            singleton[pair]+=Q(1,3*n)
    assert sum(singleton.values())==1
    base=sum((q-uniform)**2/uniform for q in singleton.values())
    assert base==Q(n-1,3)
    beta=Q(1,7)
    mix={key:(1-beta)*uniform+beta*q for key,q in singleton.items()}
    chi=sum((q-uniform)**2/uniform for q in mix.values())
    assert chi==beta*beta*base
    assert mix[(0,0)]==Q(1,n*n)+beta*Q(n-1,n*n)
    # Direct enumeration of two blocks, independently of tensor formula.
    chi2=sum((a*b-uniform**2)**2/uniform**2
             for a in mix.values() for b in mix.values())
    assert chi2==(1+chi)**2-1
results['table_divergence_exact']='PASS: n=2,4,8; one and two blocks'
# Shortcode Fourier spectrum over 2x2 binary matrices, no eigensolver rounding.
def dot(x,y): return (x&y).bit_count()%2
def outer(a,l):
    return sum(((a>>i)&1)*((l>>j)&1)<<(2*i+j) for i in range(2) for j in range(2))
for freq in range(16):
    eigen=sum(((-1)**dot(freq,outer(a,l)) for a in range(4) for l in range(4)),0)*Q(1,16)
    row0=freq&3; row1=(freq>>2)&3
    rank=0 if not(row0 or row1) else (1 if not row0 or not row1 or row0==row1 else 2)
    assert eigen==Q(1,2**rank)
    assert eigen>=0
results['shortcode_psd_spectrum']='PASS: all 16 frequencies on 2x2 matrices'
# Full Fourier/noise identity for every equivariant map with K=F2^2,W=F2^2,
# using three nontrivial rational noise laws, including output-zero shifts.
noise_laws=[{a:Q(1,16) for a in range(16)},
            {0:Q(1,3),4:Q(1,3),13:Q(1,3)},
            {2:Q(1,4),5:Q(1,4),8:Q(1,4),15:Q(1,4)}]
for code in range(256):
    offsets=[(code>>(2*w))&3 for w in range(4)]
    C=[(x&3)^offsets[x>>2] for x in range(16)]
    for z in (1,2,3):
        h=[(-1)**dot(z,C[x]) for x in range(16)]
        weights={g:Q(sum(h[x]*(-1)**dot(g,x) for x in range(16)),16)**2 for g in range(16)}
        assert sum(weights.values())==1
        assert all(not w or (g&3)==z for g,w in weights.items())
        for noise in noise_laws:
            scalar=sum(wt*Q(sum(h[x]!=h[x^a] for x in range(16)),16) for a,wt in noise.items())
            spectral=sum(w*sum(wt*dot(g,a) for a,wt in noise.items()) for g,w in weights.items())
            assert scalar==spectral
            assert min(sum(wt*dot(g,a) for a,wt in noise.items()) for g,w in weights.items() if w)<=scalar
results['equivariant_fourier_identity']='PASS: all 256 maps, 3 nonzero characters, 3 rational laws'
Path(__file__).with_name('identity_checks.json').write_text(json.dumps(results,indent=2)+'\n')
print(json.dumps(results,indent=2))
