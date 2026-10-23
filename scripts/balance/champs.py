# base camp DPS (single target, stationary): strength + strength/8 per attack reset + damaging spells / 8
# Varg: splash doubles on packed camps. Prism: + gems. growth = DPS gained per main-stat shard.
def dps(c):
    s, f = c['str'], c['foc']
    d = s * (2 if c.get('splash') else 1) + (s * (2 if c.get('splash') else 1) / 8 if c.get('reset') else 0) + c['spell'] * f / 8
    return d
old = {
 'Cassi':   dict(hp=700, str=30, foc=70, spell=2.0, reset=0, g_hp=71.25, g_str=3.5, g_foc=15),
 'Issac':   dict(hp=900, str=40, foc=100, spell=0, reset=1, g_hp=95, g_str=4.75, g_foc=10),
 'Stellar': dict(hp=750, str=35, foc=100, spell=3.4, reset=0, g_hp=75, g_str=3.5, g_foc=10),
 'Varg':    dict(hp=1000, str=50, foc=100, spell=0, reset=1, splash=1, g_hp=100, g_str=5, g_foc=10),
 'Ren':     dict(hp=900, str=40, foc=100, spell=1.25, reset=0, g_hp=100, g_str=5, g_foc=10),
 'Ryth':    dict(hp=1200, str=50, foc=100, spell=1.0, reset=1, g_hp=100, g_str=5, g_foc=10),
 'Tavi':    dict(hp=750, str=35, foc=100, spell=2.2, reset=1, g_hp=75, g_str=5, g_foc=10),
 'Prism':   dict(hp=700, str=35, foc=80, spell=2.5, reset=0, g_hp=75, g_str=3.5, g_foc=10),
 'Marcella':dict(hp=1200, str=45, foc=50, spell=2.0, reset=1, g_hp=100, g_str=5, g_foc=10),
 'Willow':  dict(hp=700, str=45, foc=105, spell=0, reset=1, g_hp=50, g_str=3, g_foc=5),
 'Vesper':  dict(hp=900, str=45, foc=100, spell=0, reset=1, g_hp=100, g_str=5, g_foc=10),
 'Vendetta':dict(hp=800, str=70, foc=100, spell=0, reset=1, g_hp=100, g_str=5, g_foc=10),
}
import copy
new = copy.deepcopy(old)
new['Cassi'].update(hp=600, g_str=3, g_foc=13, g_hp=65); new['Issac'].update(g_str=3, g_hp=80)
new['Stellar'].update(foc=85, str=30, g_foc=9); new['Varg'].update(str=40); new['Ren'].update(str=35, g_foc=9)
new['Ryth'].update(str=45); new['Marcella'].update(foc=60, g_foc=15); new['Willow'].update(str=55, foc=120)
new['Vesper'].update(str=50); new['Vendetta'].update(g_str=6); new['Prism'].update(g_str=2.5, g_hp=60, g_foc=8)
new['Tavi'].update(spell=1.4, str=45)
def main_growth(c):  # DPS per shard of the best stat
    gs = dict(c); gs['str'] += c['g_str']; a = dps(gs) - dps(c)
    gf = dict(c); gf['foc'] += c['g_foc']; b = dps(gf) - dps(c)
    return max(a, b), ('str' if a >= b else 'foc')
print(f"{'':9s} {'DPS camp':>17s} {'PV':>11s} {'DPS/shard':>16s}  {'PV/shard':>12s}  DPS a 15 shards")
for k in old:
    o, n = old[k], new[k]
    go, so = main_growth(o); gn, sn = main_growth(n)
    print(f"{k:9s} {dps(o):6.1f} -> {dps(n):5.1f} ({100*(dps(n)/dps(o)-1):+4.0f}%)  {o['hp']:4d} -> {n['hp']:4d}  {go:4.2f} -> {gn:4.2f} {sn} ({100*(gn/go-1):+4.0f}%)  {o['g_hp']:6.2f}->{n['g_hp']:5.1f}  {dps(o)+15*go:5.0f} -> {dps(n)+15*gn:5.0f} ({100*((dps(n)+15*gn)/(dps(o)+15*go)-1):+4.0f}%)")
# Prism with a bag
for G in (20, 50, 100):
    o = dict(old['Prism']); o['foc'] += 0.2 * G; n = dict(new['Prism']); n['foc'] += 1.0 * G
    print(f"Prism avec {G} gemmes: DPS {dps(o):.0f} -> {dps(n):.0f}, sort etourdissant {1.5*o['foc']:.0f} -> {1.5*n['foc']:.0f}")
print('Tavi burst (etourdissement):', 2.2*100, '->', 1.4*100, ' Stellar burst:', 2*100, '->', 2*85, ' Willow soin:', 3*105, '->', 3*120, ' Marcella sort:', 2*50, '->', 2*60)
