# Caption + label settings for this video. Read by tools/composite.py.
# Available here: T['p1'] (start of a [marker]), w('p1', 'word', nth=0) (start of a word inside a marker), END, words.

# Yellow caption words: istilah Inggris dan angka kunci (dibandingkan tanpa huruf besar & tanda baca)
HI = {'bicyclepowered', 'check', 'valve', 'suction', 'lift', 'gravity', 'feed',
      'dua', 'ratus', 'liter', 'sepuluh', 'menit', 'tiga', 'meter'}

# Whisper sometimes splits one spoken word into two. Join them back the way the script writes them.
JOIN = []

# Top pills: (start, end, text, icon)   icons: bar | warn | clock | moon | sun | wind | cal | peso | money
PILLS = [
    (T['p1'] + 0.2, w('p1', 'tanahnya') - 0.05, 'Kebun di belakang rumah', 'sun'),
    (w('p1', 'tanahnya') - 0.05, w('p1', 'sumur') - 0.05, 'Tanah kering, bibit layu', 'warn'),
    (w('p1', 'sumur') - 0.05, T['f1'] - 0.05, 'Sumur dalam: menimba capek', 'bar'),

    (T['t1'] - 0.05, T['p2'] - 0.05, 'BICYCLE-POWERED PUMP', 'bar'),

    (T['p2'] + 0.2, w('p2', 'selang') - 0.05, 'Dikayuh: air naik sedikit', 'wind'),
    (w('p2', 'selang') - 0.05, T['f2'] - 0.05, 'Air balik turun lagi', 'warn'),

    (w('f2', 'klep') - 0.05, w('f2', 'saat') - 0.05, 'Klep satu arah', 'bar'),
    (w('f2', 'saat') - 0.05, T['t2'] - 0.05, 'Buka saat hisap, tutup rapat', 'bar'),

    (T['t2'] - 0.05, T['p3'] - 0.05, 'CHECK VALVE', 'bar'),

    (T['p3'] + 0.2, w('p3', 'bocor') - 0.05, 'Air belum sampai atas', 'warn'),
    (w('p3', 'bocor') - 0.05, T['f3'] - 0.05, 'Bocor halus: hisap udara', 'warn'),

    (w('f3', 'kencangkan') - 0.05, w('f3', 'seperti') - 0.05, 'Klem + seal tape', 'bar'),
    (w('f3', 'seperti') - 0.05, T['t3'] - 0.05, 'Sedotan bocor: jalur pendek = hisap kuat', 'bar'),

    (T['t3'] - 0.05, T['p4'] - 0.05, 'SUCTION LIFT', 'bar'),

    (T['p4'] + 0.2, T['f4'] - 0.05, 'Berhenti kayuh: air berhenti', 'warn'),

    (w('f4', 'tandon') - 0.05, w('f4', 'dari') - 0.05, 'Tandon di menara 3 meter', 'bar'),
    (w('f4', 'dari') - 0.05, T['t4'] - 0.05, 'Mengalir sendiri ke bedengan', 'bar'),

    (T['t4'] - 0.05, T['payoff'] - 0.05, 'GRAVITY FEED', 'bar'),

    (T['payoff'] + 0.2, w('payoff', 'terisi') - 0.05, 'Hasilnya', 'bar'),
    (w('payoff', 'terisi') - 0.05, w('payoff', 'dan') - 0.05, '200 liter = 10 menit mengayuh', 'clock'),
    (w('payoff', 'dan') - 0.05, T['cta'] - 0.05, 'Air terus mengalir, kamu santai', 'bar'),

    (T['cta'] + 0.2, T['outro'] - 0.05, 'AMAN: pelindung rantai + dudukan terkunci', 'warn'),
]
