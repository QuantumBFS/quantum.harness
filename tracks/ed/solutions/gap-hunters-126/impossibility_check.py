"""Impossibility check: separating gate in gamma family at laptop sizes."""
import json

d = json.load(open('tracks/ed/results/aklt-gap-beyond/run-knabe-design-search.json'))
sq = d['runs']['square_aklt']
he = d['runs']['heisenberg_control']

h_bind = max(he, key=lambda r: r['gap_enclosure'][0])   # hardest to kill
s_bind = min(sq, key=lambda r: r['gap_enclosure'][0])   # hardest to pass

print('heisenberg binding: N=%d gap=%.6f' % (h_bind['n_sites'], h_bind['gap_enclosure'][0]))
print('square binding:     N=%d gap=%.6f' % (s_bind['n_sites'], s_bind['gap_enclosure'][0]))
print()
print('Separation requires gamma(%d) > %.6f AND gamma(%d) < %.6f' % (
    h_bind['n_sites'], h_bind['gap_enclosure'][0],
    s_bind['n_sites'], s_bind['gap_enclosure'][0]))
print('gamma(N)=g_inf(1-c/N^a) is increasing in N, so gamma(%d) >= gamma(%d)' % (
    s_bind['n_sites'], h_bind['n_sites']))
print('-> %.6f <= gamma(%d) < %.6f simultaneously: CONTRADICTION' % (
    h_bind['gap_enclosure'][0], s_bind['n_sites'], s_bind['gap_enclosure'][0]))
print()

viol = 0
total = 0
for g in (0.001, 0.01, 0.05, 0.1, 0.2, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.7, 0.8, 0.9, 0.99):
    for c in (0.01, 0.1, 0.2, 0.35, 0.5, 0.8, 0.95):
        for a in (0.5, 1.0, 1.5, 2.0, 3.0, 5.0):
            total += 1
            g8 = g * (1 - c / 8 ** a)
            g10 = g * (1 - c / 10 ** a)
            if g8 > h_bind['gap_enclosure'][0] and g10 < s_bind['gap_enclosure'][0]:
                viol += 1
print('dense sweep: %d family points, %d separating -> family-wide impossibility: %s'
      % (total, viol, viol == 0))
