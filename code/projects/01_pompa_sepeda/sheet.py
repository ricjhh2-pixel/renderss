# Momen yang diambil untuk contact sheet (16 frame, 4x4). Tersedia: T, w(), END.
TIMES = [
    ('hook', T['hook'] + 2.0),
    ('p1 kebun kering', w('p1', 'tanahnya') + 0.2),
    ('p1 sumur', w('p1', 'sumur') + 0.5),
    ('f1 sepeda di dudukan', w('f1', 'dudukan') + 0.5),
    ('t1 BICYCLE-POWERED PUMP', T['t1'] + 0.5),
    ('p2 air balik', w('p2', 'turun') + 0.1),
    ('f2 klep satu arah', w('f2', 'klep') + 0.5),
    ('t2 CHECK VALVE', T['t2'] + 0.5),
    ('p3 bocor halus', w('p3', 'bocor') + 0.3),
    ('f3 klem + seal', w('f3', 'kencangkan') + 0.4),
    ('t3 SUCTION LIFT', T['t3'] + 0.5),
    ('p4 berhenti kayuh', w('p4', 'berhenti') + 0.4),
    ('f4 tandon menara', w('f4', 'tandon') + 0.5),
    ('t4 GRAVITY FEED', T['t4'] + 0.5),
    ('payoff', T['payoff'] + 1.5),
    ('cta', T['cta'] + 2.0),
]
