# Efek suara untuk video ini. Dibaca oleh tools/mix_sfx.py.
# File tersedia (dari tools/make_sfx.py): pop-a, pop-b, click-soft-a, click-soft-b, whoosh-short-a,
# impact-bass, hammer, bolt, chain, driver, powerdown, bubbles, meter (.wav)

# transisi antar bagian
for tag in ('p1', 'f1', 't1', 'p2', 'f2', 't2', 'p3', 'f3', 't3', 'p4', 'f4', 't4', 'payoff', 'cta', 'outro'):
    cue('whoosh-short-a.wav', T[tag] - 0.05, None, -18, 0.0, 0.15)

# hook: sepeda rusak -> penyiram kebun
cue('impact-bass.wav', T['hook'] + 0.05, None, -12, 0.0, 0.3)
cue('pop-a.wav', w('hook', 'sepeda', 0), None, -12)
cue('pop-b.wav', w('hook', 'sepeda', 1), None, -11)
cue('bubbles.wav', w('hook', 'menyiram'), 1.6, -14, 0.1, 0.3)

# p1: kebun kering, bibit layu, sumur dalam
cue('click-soft-a.wav', w('p1', 'tanahnya'), None, -15)
cue('click-soft-b.wav', w('p1', 'layu'), None, -14)
cue('impact-bass.wav', w('p1', 'sumur'), None, -14, 0.0, 0.3)

# f1: angkat sepeda ke dudukan, sabuk, selang, tandon
cue('chain.wav', w('f1', 'dudukan') - 0.2, None, -12)
cue('bolt.wav', w('f1', 'sabuk') - 0.1, None, -11)
cue('bubbles.wav', w('f1', 'selang'), 1.8, -13, 0.1, 0.3)
cue('pop-b.wav', w('f1', 'tandon'), None, -10)
cue('pop-a.wav', T['t1'] - 0.05, None, -11)

# p2: air naik lalu turun lagi
cue('bubbles.wav', w('p2', 'dikayuh'), 1.6, -12, 0.1, 0.2)
cue('powerdown.wav', w('p2', 'turun') - 0.1, 1.2, -15, 0.0, 0.2)

# f2: klep satu arah
cue('click-soft-b.wav', w('f2', 'klep'), None, -12)
cue('click-soft-a.wav', w('f2', 'membuka'), None, -13)
cue('click-soft-b.wav', w('f2', 'menutup'), None, -12)
cue('bubbles.wav', w('f2', 'dihisap'), 1.4, -14, 0.1, 0.2)
cue('pop-a.wav', T['t2'] - 0.05, None, -11)

# p3: sambungan bocor halus
cue('click-soft-a.wav', w('p3', 'bocor'), None, -15)
cue('click-soft-b.wav', w('p3', 'udara'), None, -14)

# f3: kencangkan klem, seal tape, turunkan pompa
cue('bolt.wav', w('f3', 'kencangkan'), None, -10)
cue('click-soft-a.wav', w('f3', 'lilitkan'), None, -13)
cue('bubbles.wav', w('f3', 'turunkan'), 1.5, -13, 0.1, 0.3)
cue('pop-a.wav', T['t3'] - 0.05, None, -11)

# p4: berhenti mengayuh -> air berhenti
cue('powerdown.wav', w('p4', 'berhenti'), 1.5, -12, 0.0, 0.3)

# f4: tandon di menara 3 meter, air mengalir sendiri
cue('impact-bass.wav', w('f4', 'menara'), None, -13, 0.0, 0.3)
cue('bubbles.wav', w('f4', 'mengalir'), 2.0, -12, 0.1, 0.4)
cue('pop-a.wav', T['t4'] - 0.05, None, -11)

# payoff: 200 liter ~ 10 menit mengayuh, air terus mengalir
cue('meter.wav', T['payoff'], 2.0, -16, 0.1, 0.3)
cue('bubbles.wav', w('payoff', 'terisi'), 2.0, -13, 0.1, 0.4)
cue('pop-b.wav', w('payoff', 'santai'), None, -11)

# cta: pelindung rantai + dudukan terkunci
cue('driver.wav', T['cta'] + 0.5, 1.3, -14, 0.0, 0.1)
