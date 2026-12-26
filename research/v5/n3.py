from ctx import *
import numpy as np,pandas as pd
def L(d,c='rt'):
    x=d[c];p=lambda a,b:x[(d.y>=a)&(d.y<=b)].mean();y=d.y.nunique();eq=d.sort_values('t')[c].cumsum();dd=(eq.cummax()-eq).max()
    return f'n{len(d):5d} ({len(d)/16.6/52:.1f}/tuần) TB {x.mean():+.3f} t{x.mean()/x.std()*len(x)**.5:+.1f} | {p(2010,2018):+.3f} {p(2019,2022):+.3f} {p(2023,2026):+.3f} | tổng {x.sum():.0f}R DD {dd:.0f}R'
if __name__=='__main__':
  print('== Vùng nhiễu: bước kiểm tra và số lần vào')
  for s,bp in (('nas',.5),('spx',.7),('vnas',.5),('vspx',.7),('vrut',1.5),('dax',.7)):
      for st in (30,15,10,5):
          for mx in (1,2,3):
              try: d=N(s,bp=bp,slip=.5,fa=.3,step=st,max=mx)
              except Exception as ex: print(s,ex);break
              if len(d)<100: continue
              print(f'{s:5s} bước {st:2d} max {mx}',L(d),('| lần 2+ %+.3f (%d)'%(d[d.nth>1].rt.mean(),(d.nth>1).sum())) if mx>1 else '')
