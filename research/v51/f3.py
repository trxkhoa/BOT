from f2 import *
pd.options.display.width=250
print('KHÔNG PHÍ: số cấu hình |t|>3,5 và cách mạnh nhất theo mode; R/lệnh và phí hòa vốn')
for s in S+['nuj0','neu0']:
    if s.startswith('n'): continue
    o=load(s,1).reset_index();o=o[o.N>1500]
    for m,g in o.groupby('mode'):
        b=g.sort_values('T',ascending=False).iloc[0];print(f"{s:4s} mode {m} | t tb {g['T'].mean():+.1f} max {b['T']:+.1f} ({int(b.r0)}-{int(b.r1)} sl{int(b.sl)} flat{int(b.flat)} {b.ex}) M {b.M:+.3f} kỳ {b.m0:+.3f} {b.m1:+.3f} {b.m2:+.3f} {b.m3:+.3f}")
