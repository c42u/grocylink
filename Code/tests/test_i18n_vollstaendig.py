"""Prueft, dass jeder verwendete Uebersetzungsschluessel auch existiert.

Anlass: In 1.7.0 standen in der Oberflaeche Rohschluessel -- "keys.title"
statt "App-Zugaenge", "keys.device" statt "Geraet". Zwei Ursachen, die kein
bestehender Test bemerkt hat:

1. Fuenf Schluessel wurden in `index.html` verwendet, aber nie in `i18n.js`
   angelegt.
2. Ein ganzer Satz Schluessel landete beim Einfuegen im **englischen** Block,
   nicht im deutschen. Auf Deutsch fehlten sie damit, auf Englisch standen
   deutsche Texte.

`t()` gibt bei einem unbekannten Schluessel den Schluessel selbst zurueck --
das faellt nur auf, wenn jemand hinsieht. Dieser Test sieht hin.
"""

import os
import re
import sys

CODE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
I18N = os.path.join(CODE, 'static', 'i18n.js')
APP_JS = os.path.join(CODE, 'static', 'app.js')
HTML = os.path.join(CODE, 'templates', 'index.html')


def _bloecke():
    """Alle Schluessel je Sprachblock, inklusive moeglicher Duplikate."""
    text = open(I18N, encoding='utf-8').read()
    teile = re.findall(r"^  ([a-z]+): \{(.*?)^  \}", text, re.M | re.S)
    return {name: re.findall(r"^\s*'([a-z0-9_.]+)':", teil, re.M)
            for name, teil in teile}


def test_alle_sprachen_haben_dieselben_schluessel():
    bloecke = _bloecke()
    assert {'de', 'en', 'sv'} <= bloecke.keys()
    de = set(bloecke['de'])
    assert de, "im deutschen Block wurde kein Schluessel gefunden"
    for name, schluessel in bloecke.items():
        assert de == set(schluessel), name


def test_verwendete_schluessel_sind_angelegt():
    vorhanden = set.intersection(*(set(keys) for keys in _bloecke().values()))

    verwendet = set()
    html = open(HTML, encoding='utf-8').read()
    verwendet |= set(re.findall(r'data-i18n="([a-z0-9_.]+)"', html))
    js = open(APP_JS, encoding='utf-8').read()
    verwendet |= set(re.findall(r"\bt\('([a-z0-9_.]+)'\)", js))

    fehlend = sorted(verwendet - vorhanden)
    assert not fehlend, (
        "diese Schluessel werden verwendet, stehen aber nicht in allen "
        "Sprachen: %s" % fehlend)


def test_keine_doppelten_schluessel_je_sprache():
    """Ein zweites Vorkommen ueberschreibt das erste stillschweigend."""
    for name, gefunden in _bloecke().items():
        doppelt = sorted({k for k in gefunden if gefunden.count(k) > 1})
        assert not doppelt, "%s enthaelt Schluessel doppelt: %s" % (name, doppelt)
