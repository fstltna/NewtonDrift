"""Builds NewtonDrift.pkg and the savers in modules/ with tntk, without NTK.  See README.md.

    python3 pkg/build.py /path/to/tntk "/path/to/folder holding the Newton 2.1 platform file"

tntk has no DefConst, so this makes each constant a build-time global and also
a slot of the application view, where the methods find it by inheritance.  It
also joins split strings and rewrites the escapes tntk gets wrong.
"""
import glob, os, re, subprocess, sys, tempfile, shutil, struct
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here); sys.path.insert(0, here)
from shrink import shrink
tntk, platform = sys.argv[1:3]
subprocess.run([sys.executable, here + '/join.py'], check=True)

def chop(t):                                        # tntk's parser needs short lines
    return ' &\n'.join('"%s"' % x for x in re.findall(r'(?:\\.|[^\\]){1,80}', t))
STR = r'"(?:[^"\\]|\\.)*"'
def fixstr(m):
    t = ''.join(x[1:-1] for x in re.findall(STR, m.group())).replace('\\n', '\\r')     # a Newton line ends with CR
    return chop(t) if len(t) > 400 else '"' + t + '"'
def clean(src):
    src = '\n'.join(re.sub(r'(' + STR + r')|//.*', lambda m: m.group(1) or '', l) for l in src.split('\n'))
    return re.sub(STR + r'(?:\s*' + STR + ')*', fixstr, src)

DETACH = '''DefGlobalFn('Detach, func(x) begin
  if IsFunction(x) then begin
    if x.argFrame then begin
      x.argFrame._nextArgFrame := nil; x.argFrame._parent := nil; x.argFrame._implementor := nil;
    end;
  end
  else if IsFrame(x) or IsArray(x) then foreach v in x do Detach(v);
end);
'''                                                 # functions remember the build script's variables; drop that
def package(out, name, kind, dest, checks):
    with tempfile.TemporaryDirectory() as t:
        open(t + '/main.newt', 'w').write(out)
        open(t + '/p.nprj', 'w').write('{parts: [{main: "main.newt", files: []%s}], name: "%s:fstltna", '
            'copyright: "(C) 2026 Marisa Giancarla", platform: "Newton 2.1"}\n' % (", type: 'auto" if kind == 'auto' else '', name))
        r = subprocess.run([os.path.abspath(tntk), '-c', '-P', platform, t + '/p.nprj'], capture_output=True)
        err = r.stderr.decode('latin-1')
        if r.returncode or 'xception' in err or 'rror' in err or not os.path.exists(t + '/p.pkg'):
            sys.exit(err + r.stdout.decode('latin-1')[-1500:])
        pkg = shrink(open(t + '/p.pkg', 'rb').read()); open(t + '/p.pkg', 'wb').write(pkg)
        # an unpatched tntk produces functions that unbalance the Newton's stack
        for c in checks:
            r = subprocess.run([sys.executable, root + '/tests/' + c, t + '/p.pkg'], capture_output=True, text=True)
            if r.returncode: sys.exit('%s not saved (%s). Has newt0-fixes.patch been applied to tntk?\n%s' % (dest, c, r.stdout + r.stderr))
        shutil.copy(t + '/p.pkg', root + '/' + dest)
    print(dest, len(pkg), 'bytes')

# --- the application
src = clean(open(root + '/NewtonDrift.ns').read())
src, scripts = src[:src.index('InstallScript :=')], src[src.index('InstallScript :='):]
names = re.findall(r"^DefConst\('(\w+)", src, re.M)
# things NTK takes from its platform file that tntk doesn't
src = src.replace('RelBounds(', ':DrRelBounds(')
def bits(im):
    im = im.convert('1'); d = struct.pack('>IHHhhhh', 0, 4, 0, 0, 0, 32, 32)
    for y in range(32): d += struct.pack('>I', sum(1 << (31 - x) for x in range(32) if im.getpixel((x, y)) == 0))
    return 'MakeBinaryFromHex(%s, \'bits)' % chop(d.hex().upper())
out = "DefGlobalFn('DefConst, func(s, v) DefGlobalVar(s, v));\nDefGlobalFn('vfPen, func(n) n * 256);\nDefGlobalFn('vfRound, func(n) n * 16777216);\nDefConst('kAppSymbol, '|NewtonDrift:fstltna|);\n" + src
# plain numbers go straight into the code, as NTK would do it
for n, v in re.findall(r"^DefConst\('(\w+), (-?\d+)\);", out, re.M): out = re.sub(r"(?<!')\b%s\b" % n, v, out); names.remove(n)
slots = [n for n in names if n not in ('kDrBase', 'kDrWatcher') and not re.fullmatch(r'kDrPic\d+|kDrBtn\d+', n)] + ['kAppSymbol']
out += '\nlocal form := Clone(kDrBase);\n' + ''.join('form.%s := %s;\n' % (n, n) for n in slots)
out += 'form.DrRelBounds := func(l, t, w, h) {left: l, top: t, right: l + w, bottom: t + h};\n' + DETACH + 'Detach(form);\n'
icon = Image.open(root + '/icon/NewtonDrift-icon.png')
out += 'local part := Clone({});\n' + scripts.replace('InstallScript :=', 'part.InstallScript :=').replace('RemoveScript :=', 'part.RemoveScript :=')
out = re.sub(r"SetPartFrameSlot\('(\w+), (\w+)\)", r'part.\1 := \2', out) + 'Detach(part);\n'
out += "{app: kAppSymbol, text: \"NewtonDrift\", theForm: form, watcher: part.watcher, InstallScript: part.InstallScript, RemoveScript: part.RemoveScript,\n icon: {bits: %s, mask: %s, bounds: {left: 0, top: 0, right: 32, bottom: 32}}}\n" % (
    bits(icon), bits(Image.new('1', (32, 32), 0)))
package(out, 'NewtonDrift', 'form', 'NewtonDrift.pkg', ['pkgcheck.py'])

# --- the savers
# The Newton calls InstallScript with the part frame alone, and keeps the frame it gives back
# until the package goes.  NTK puts this around an auto part's own two scripts; tntk doesn't.
WRAPPER = '''
part.InstallScript := func(partFrame) begin
  local removeFrame := EnsureInternal({removeScript: partFrame.devRemoveScript});
  partFrame:devInstallScript(partFrame, removeFrame);
  return removeFrame;
end;
'''
for f in sorted(glob.glob(root + '/modules/*.ns')):
    n = os.path.basename(f)[:-3]; src = clean(open(f).read())
    src = src.replace('InstallScript :=', 'part.devInstallScript :=').replace('RemoveScript :=', 'part.devRemoveScript :=') + WRAPPER
    src = re.sub(r"SetPartFrameSlot\('(\w+), (\w+)\)", r'part.\1 := \2', src)
    package("DefGlobalFn('DefConst, func(s, v) DefGlobalVar(s, v));\nlocal part := Clone({});\n" + src + DETACH + 'Detach(part);\npart\n',
            n, 'auto', 'modules/%s.pkg' % n, ['pkgcheck.py'])
