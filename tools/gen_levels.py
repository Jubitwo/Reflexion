"""Erzeugt und prüft Laser-Level für das Reflexions-Rätsel.
Semantik identisch zum JavaScript im Spiel:
- '/' : (dx,dy) -> (-dy,-dx)   '\\' : (dx,dy) -> (dy,dx)
- Strahlteiler 'S/' 'S\\': Strahl geht geradeaus weiter UND wird reflektiert
- Ziele (targets) sind durchlässig, alle müssen getroffen werden
- Sperrzonen (eyes) dürfen nicht getroffen werden (Strahl endet dort)
- Mauern, Rand und Laser selbst stoppen den Strahl
"""
import json, random, itertools, sys

def refl(s, dx, dy):
    return (-dy, -dx) if s == '/' else (dy, dx)

def trace(L, state):
    W, H = L['w'], L['h']
    walls = {tuple(w) for w in L['walls']}
    eyes = {tuple(e) for e in L.get('eyes', [])}
    targets = {tuple(t) for t in L['targets']}
    el = {}
    for i, m in enumerate(L['mirrors']):
        s = state[m['ri']] if m.get('r') else m['s']
        el[(m['x'], m['y'])] = ('S' if m.get('split') else 'M', s)
    lz = L['laser']
    q = [(lz['x'], lz['y'], lz['dx'], lz['dy'])]
    seen = set(); hit = set(); bad = False
    while q:
        x, y, dx, dy = q.pop()
        while True:
            x += dx; y += dy
            if x < 0 or y < 0 or x >= W or y >= H or (x, y) in walls or (x == lz['x'] and y == lz['y']):
                break
            if (x, y) in eyes:
                bad = True; break
            if (x, y) in targets:
                hit.add((x, y))
            k = (x, y, dx, dy)
            if k in seen: break
            seen.add(k)
            if (x, y) in el:
                kind, s = el[(x, y)]
                ndx, ndy = refl(s, dx, dy)
                if kind == 'S':
                    q.append((x, y, ndx, ndy))  # reflektierter Teil
                else:
                    dx, dy = ndx, ndy
    return hit == targets and not bad

def solve(L):
    """Folgt dem Strahl und verzweigt nur an Spiegeln, die der Strahl wirklich trifft."""
    W, H = L['w'], L['h']
    walls = {tuple(w) for w in L['walls']}
    eyes = {tuple(e) for e in L.get('eyes', [])}
    targets = {tuple(t) for t in L['targets']}
    el = {(m['x'], m['y']): m for m in L['mirrors']}
    lz = L['laser']
    results = []
    def run(assign, beams, seen, hit):
        beams = list(beams); seen = set(seen); hit = set(hit)
        while beams:
            x, y, dx, dy = beams.pop()
            while True:
                x += dx; y += dy
                if x < 0 or y < 0 or x >= W or y >= H or (x, y) in walls or (x == lz['x'] and y == lz['y']): break
                if (x, y) in eyes: return
                if (x, y) in targets: hit.add((x, y))
                k = (x, y, dx, dy)
                if k in seen: break
                seen.add(k)
                m = el.get((x, y))
                if m:
                    if m.get('r'):
                        key = (x, y)
                        if key not in assign:
                            for s in '/\\':
                                a2 = dict(assign); a2[key] = s
                                run(a2, beams + [(x - dx, y - dy, dx, dy)], seen - {k}, hit)
                            return
                        s = assign[key]
                    else:
                        s = m['s']
                    ndx, ndy = refl(s, dx, dy)
                    if m.get('split'): beams.append((x, y, ndx, ndy))
                    else: dx, dy = ndx, ndy
        if hit == targets: results.append(assign)
    run({}, [(lz['x'], lz['y'], lz['dx'], lz['dy'])], set(), set())
    def cost(a): return sum(1 for (x, y), s in a.items() if el[(x, y)]['s'] != s)
    # Startzustand schon gelöst?
    init_ok = any(cost(a) == 0 for a in results)
    if not results: return [], None, None, init_ok
    best = min(cost(a) for a in results)
    ba = next(a for a in results if cost(a) == best)
    rot = [m for m in L['mirrors'] if m.get('r')]
    sol = tuple(ba.get((m['x'], m['y']), m['s']) for m in rot)
    return results, best, sol, init_ok

DIRS = [(1,0),(-1,0),(0,1),(0,-1)]

def turn_options(dx, dy):
    # neue Richtung nach 90°-Knick und dafür nötiger Spiegel
    out = []
    for s in '/\\':
        out.append((refl(s, dx, dy), s))
    return out

def gen(rng, W, H, turns, decoys, walls_n, fixed_n=0, n_targets=1, eyes_n=0, splitter=False, branch_turns=2):
    # Laser am linken/rechten/oberen Rand
    side = rng.choice(['L', 'R', 'T'])
    if side == 'L': x, y, dx, dy = 0, rng.randrange(H), 1, 0
    elif side == 'R': x, y, dx, dy = W-1, rng.randrange(H), -1, 0
    else: x, y, dx, dy = rng.randrange(W), 0, 0, 1
    laser = dict(x=x, y=y, dx=dx, dy=dy)
    occ = {(x, y)}
    path_cells = []
    mirrors = []

    def walk(x, y, dx, dy, nturns, allow_split):
        cells = []
        turns_left = nturns
        splits_left = int(allow_split)
        split_done = splits_left == 0
        for _ in range(400):
            if turns_left == 0 and split_done:
                break
            # gerade Strecke
            L = rng.randint(1, 4)
            ok = True
            for i in range(L):
                nx, ny = x+dx, y+dy
                if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in occ:
                    ok = False; break
                x, y = nx, ny; occ.add((x, y)); cells.append((x, y))
            if not ok: return None
            if turns_left == 0 and split_done: break
            # Knick an aktueller Zelle: Zelle braucht mind. eine weitere freie Zelle in neuer Richtung
            opts = turn_options(dx, dy)
            rng.shuffle(opts)
            for (ndx, ndy), s in opts:
                nx, ny = x+ndx, y+ndy
                if 0 <= nx < W and 0 <= ny < H and (nx, ny) not in occ:
                    break
            else:
                return None
            cells.pop()  # Spiegelzelle ist keine freie Wegzelle
            use_split = (not split_done) and turns_left <= nturns - 1 and rng.random() < .5
            if not split_done and turns_left == 1: use_split = True
            if use_split:
                mirrors.append(dict(x=x, y=y, s=s, r=1, split=1))
                splits_left -= 1
                split_done = splits_left == 0
                # reflektierter Ast
                br = walk(x, y, ndx, ndy, branch_turns, False)
                if br is None: return None
                cells.append(('BRANCH', br))
                # Hauptstrahl geht geradeaus weiter
                nx, ny = x+dx, y+dy
                if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in occ: return None
                continue
            mirrors.append(dict(x=x, y=y, s=s, r=1))
            turns_left -= 1
            dx, dy = ndx, ndy
        # Endstück
        L = rng.randint(1, 3)
        for i in range(L):
            nx, ny = x+dx, y+dy
            if not (0 <= nx < W and 0 <= ny < H) or (nx, ny) in occ: break
            x, y = nx, ny; occ.add((x, y)); cells.append((x, y))
        return cells

    res = walk(x, y, dx, dy, turns, splitter)
    if res is None: return None
    # Wegzellen und Äste einsammeln
    branches = []
    def flat(c, out):
        for e in c:
            if isinstance(e, tuple) and len(e) == 2 and e[0] == 'BRANCH':
                b = []; flat(e[1], b); branches.append(b)
            else: out.append(e)
    main = []; flat(res, main)
    if len(main) < 2: return None
    targets = [main[-1]]
    for b in branches:
        if len(b) < 1: return None
        targets.append(b[-1])
    # zusätzliche Ziele als Kontrollpunkte auf dem Weg
    pool = [c for c in main[:-1]]
    rng.shuffle(pool)
    while len(targets) < n_targets and pool:
        targets.append(pool.pop())
    allpath = set(main) | {c for b in branches for c in b} | {(m['x'], m['y']) for m in mirrors} | {(laser['x'], laser['y'])}
    # Sperrzonen und Mauern, Lockspiegel abseits des Weges
    free = [(a, b) for a in range(W) for b in range(H) if (a, b) not in allpath]
    rng.shuffle(free)
    # bevorzugt Zellen in Zeilen/Spalten des Weges (verlockend)
    rows = {c[1] for c in allpath}; cols = {c[0] for c in allpath}
    tempting = [c for c in free if c[1] in rows or c[0] in cols]
    other = [c for c in free if c not in tempting]
    def take(lst):
        return lst.pop() if lst else None
    eyes = []
    for _ in range(eyes_n):
        c = take(tempting) or take(other)
        if c: eyes.append(c)
    for _ in range(decoys):
        c = take(tempting) or take(other)
        if c: mirrors.append(dict(x=c[0], y=c[1], s=rng.choice('/\\'), r=1))
    walls = []
    for _ in range(walls_n):
        c = take(other) or take(tempting)
        if c: walls.append(c)
    # einige Spiegel fest (mit richtiger Stellung, oder Lockspiegel fest)
    path_m = [m for m in mirrors if (m['x'], m['y']) in allpath and not m.get('split')]
    rng.shuffle(path_m)
    for m in path_m[:fixed_n]:
        m['r'] = 0
    # Startstellung verwürfeln
    for m in mirrors:
        if m.get('r') and rng.random() < .65:
            m['s'] = '/' if m['s'] == '\\' else '\\'
    L = dict(w=W, h=H, laser=laser, targets=[list(t) for t in targets], walls=[list(w) for w in walls],
             eyes=[list(e) for e in eyes], mirrors=mirrors)
    return L

CFG = {
    'leicht':  dict(W=8, H=6, turns=(2, 3), decoys=(1, 2), walls=(2, 4)),
    'mittel':  dict(W=9, H=7, turns=(4, 4), decoys=(3, 4), walls=(4, 6), fixed=1, eyes=(0, 1)),
    'schwer':  dict(W=10, H=7, turns=(5, 6), decoys=(5, 6), walls=(5, 7), fixed=1, targets=2, eyes=(1, 2)),
    'extra':   dict(W=10, H=8, turns=(5, 6), decoys=(6, 8), walls=(5, 8), fixed=2, targets=3, eyes=(2, 3), splitter=True),
    # Meister: größeres Feld, zwei Strahlteiler, vier Ziele
    'meister': dict(W=11, H=8, turns=(5, 7), decoys=(7, 9), walls=(6, 9), fixed=2, targets=4, eyes=(3, 4), splitter=2),
}

def make(level, n, seed):
    rng = random.Random(seed)
    c = CFG[level]; out = []; tries = 0
    while len(out) < n and tries < 200000:
        tries += 1
        L = gen(rng, c['W'], c['H'], rng.randint(*c['turns']), rng.randint(*c['decoys']), rng.randint(*c['walls']),
                c.get('fixed', 0), c.get('targets', 1), rng.randint(*c.get('eyes', (0, 0))), c.get('splitter', False))
        if not L: continue
        nrot = sum(1 for m in L['mirrors'] if m.get('r'))
        if nrot > (18 if level == 'meister' else 15): continue
        sols, best, bestsol, init_ok = solve(L)
        if not sols or init_ok: continue
        need = {'leicht': 2, 'mittel': 3, 'schwer': 5, 'extra': 6, 'meister': 8}[level]
        maxsol = {'leicht': 99, 'mittel': 8, 'schwer': 4, 'extra': 2, 'meister': 2}[level]
        if best < need or len(sols) > maxsol: continue
        # Ziel darf nicht direkt am Rand-Laser kleben
        L['best'] = best; L['sol'] = ''.join(bestsol); L['nsol'] = len(sols)
        for m in L['mirrors']: m.pop('ri', None)
        out.append(L)
    return out

if __name__ == '__main__':
    res = {}
    seeds = {'leicht': 11, 'mittel': 22, 'schwer': 33, 'extra': 44, 'meister': 55}
    counts = {'leicht': 5, 'mittel': 6, 'schwer': 6, 'extra': 7, 'meister': 6}
    only = sys.argv[1:] or list(CFG)
    for k in only:
        res[k] = make(k, counts[k], seeds[k])
        print(k, [(L['best'], L['nsol'], len([m for m in L['mirrors'] if m.get('r')])) for L in res[k]], file=sys.stderr)
    out = sys.stdout if len(only) < len(CFG) else open('levels.json', 'w')
    json.dump(res, out, separators=(',', ':'))
