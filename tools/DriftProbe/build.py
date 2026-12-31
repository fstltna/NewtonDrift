"""Builds DriftProbe.pkg with tntk, without NTK.

    python3 build.py /path/to/tntk /path/to/tntk/examples/native /path/to/NewtonDaB

tntk needs newt0-fixes.patch, as for NewtonDaB; its package checks are used too.
"""
import os, re, subprocess, sys, tempfile, shutil
here = os.path.dirname(os.path.abspath(__file__)); tntk, platform, dab = map(os.path.abspath, sys.argv[1:4])
src = open(here + '/DriftProbe.ns').read()
assert src.isascii()
open(here + '/DriftProbe.f', 'w', newline='').write(src.replace('\n', '\r'))       # for NTK on a Mac
src = '\n'.join(re.sub(r'("(?:[^"\\]|\\.)*")|//.*', lambda m: m.group(1) or '', l) for l in src.split('\n'))
src = src.replace('\\n', '\\r')                              # a Newton line ends with CR
out = "DefGlobalFn('DefConst, func(s, v) DefGlobalVar(s, v));\nDefGlobalFn('vfPen, func(n) n * 256);\nDefConst('kAppSymbol, '|DriftProbe:fstltna|);\n" + src + '''
local form := Clone(kProbeBase);
form.kAppSymbol := kAppSymbol;
DefGlobalFn('Detach, func(x) begin
  if IsFunction(x) then begin
    if x.argFrame then begin
      x.argFrame._nextArgFrame := nil; x.argFrame._parent := nil; x.argFrame._implementor := nil;
    end;
  end
  else if IsFrame(x) or IsArray(x) then foreach v in x do Detach(v);
end);
Detach(form);
{app: kAppSymbol, text: "DriftProbe", theForm: form}
'''
with tempfile.TemporaryDirectory() as t:
    open(t + '/main.newt', 'w').write(out)
    open(t + '/DriftProbe.nprj', 'w').write('{parts: [{main: "main.newt", files: []}], name: "DriftProbe:fstltna", copyright: "(C) 2026 Marisa Giancarla", platform: "Newton 2.1"}\n')
    r = subprocess.run([tntk, '-c', '-P', platform, t + '/DriftProbe.nprj'], capture_output=True)
    err = r.stderr.decode('latin-1')
    if r.returncode or 'rror' in err or 'xception' in err or not os.path.exists(t + '/DriftProbe.pkg'):
        sys.exit(err + r.stdout.decode('latin-1')[-1500:])
    sys.path.insert(0, dab + '/pkg'); from shrink import shrink
    pkg = shrink(open(t + '/DriftProbe.pkg', 'rb').read()); open(t + '/DriftProbe.pkg', 'wb').write(pkg)
    if subprocess.run([sys.executable, dab + '/tests/pkgcheck.py', t + '/DriftProbe.pkg']).returncode: sys.exit('Not saved.')
    shutil.copy(t + '/DriftProbe.pkg', here + '/DriftProbe.pkg')
print('DriftProbe.pkg', len(pkg), 'bytes')
