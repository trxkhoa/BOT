import re,sys
s=open(sys.argv[1],encoding='utf-8-sig').read()
s=re.sub(r'^#property.*$','',s,flags=re.M); s=re.sub(r'^#include.*$','',s,flags=re.M)
s=re.sub(r'^input group.*$','',s,flags=re.M)
names=re.findall(r'^input\s+(\w+)\s+(\w+)\s*=',s,flags=re.M)
s=re.sub(r'^input\s+','',s,flags=re.M)
# mảng động và tham số mảng
s=re.sub(r'(\w+)\s*&(\w+)\[\]',r'Arr<\1> &\2',s)
s=re.sub(r'(\w+)\s+&(\w+)\[\]',r'Arr<\1> &\2',s)
s=re.sub(r'^(\s*)(\w+)(\s+)(\w+)\[\];',r'\1Arr<\2>\3\4;',s,flags=re.M)
s=s.replace('SEEK_END','SEEK_ENDX')
# khai báo trước
prot=[]
body=s
for m in re.finditer(r'^(int|void|bool|double|string|datetime|long|ulong)\s+(\w+)\(([^;{}]*)\)\s*\n?\s*\{',s,flags=re.M):
    prot.append(f"{m.group(1)} {m.group(2)}({re.sub(r'=[^,)]*','',m.group(3))});")
i=s.index('//--- biến toàn cục')
s=s[:i]+'\n'.join(prot)+'\n'+s[i:]
setp='void SetInput(const std::string&k,const std::string&v){\n'
for t,n in names:
    c={'string':'string(v)','bool':'(bool)atoi(v.c_str())','int':'atoi(v.c_str())','long':'atoll(v.c_str())','double':'atof(v.c_str())'}.get(t,f'({t})atoi(v.c_str())')
    setp+=f'  if(k=="{n}"){{{n}={c};return;}}\n'
setp+='  fprintf(stderr,"unknown input %s\\n",k.c_str());exit(2);\n}\n'
s=re.sub(r'"(?:[^"\\\n]|\\.)*"',lambda m:'string('+m.group(0)+')',s)
print('#include "shim.hpp"\n'+s+setp+'#include "main.hpp"')
