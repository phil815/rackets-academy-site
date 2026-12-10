# Gutscheinshop und Spa-Pass-Seite bauen

Aus dem Hauptordner der Website:

    python3 tools/gutscheine/build_de.py tools/gutscheine/gv.css de/gift-vouchers.html
    python3 tools/gutscheine/tr.py fr de/gift-vouchers.html fr/gift-vouchers.html
    python3 tools/gutscheine/tr.py en de/gift-vouchers.html gift-vouchers.html
    python3 tools/gutscheine/build_pass.py .
    python3 tools/ux_nav.py

Kacheln, Preise und Texte stehen in build_de.py (Deutsch), Übersetzungen in tr.py.
Die Pass-Seite nimmt die Gutscheinseite als Rahmen, darum zuletzt bauen.
