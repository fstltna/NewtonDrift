#!/usr/bin/env python3
"""Puts the sources together, with Unix line ends (.ns) and Mac line ends (.f, for NTK):
NewtonDrift from src/, with Starfield built in, and each other saver's package from
savers/ into modules/.  A saver's pictures may be in savers/<Name>-art.ns."""
import glob, os
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def save(name, t):
    assert t.isascii() and '\r' not in t and '\t' not in t, name
    open(root + '/' + name + '.ns', 'w').write(t); open(root + '/' + name + '.f', 'w', newline='').write(t.replace('\n', '\r'))
read = lambda f: open(root + '/' + f).read().rstrip('\n') + '\n\n'
stars = read('savers/Starfield.ns').replace("DefConst('kSaver,", "DefConst('kDrStarfield,") + "DefConst('kDrBuiltIn, [kDrStarfield]);\n\n"
save('NewtonDrift', read('src/views.ns') + stars + read('src/stage.ns') + read('src/base.ns') + read('src/watch.ns'))
os.makedirs(root + '/modules', exist_ok=True)
for f in sorted(glob.glob(root + '/savers/*.ns')):
    n = os.path.basename(f)[:-3]
    if n in ('register', 'Starfield') or n.endswith('-art'): continue
    art = read('savers/%s-art.ns' % n) if os.path.exists(root + '/savers/%s-art.ns' % n) else ''
    save('modules/Drift' + n, art + read(f[len(root) + 1:]) + read('savers/register.ns'))
