# www.fubar.cz

Statický web společnosti FUBAR a.s. — čisté HTML, CSS a trocha JavaScriptu, bez build kroku a bez serverové části.

## Struktura

- `NEW/` – soubory webu; obsah této složky se nahrává na webový server
  - `index.html`, `sluzby.html`, `reference.html`, `starsi_reference.html`, `nas-tym.html`, `kontakty.html`
  - `css/` – styly (`style.css`) a vlastní písma (`fonts.css`)
  - `fonts/`, `images/`, `icons/`, `js/main.js` (mobilní menu a hlavička)
- `reference_1.xml` – aktuální reference (export z databáze)
- `reference_2.xml` – starší reference (export z databáze)
- `generuj_reference.py` – z XML vygeneruje sekce referencí v `NEW/reference.html` a celou stránku `NEW/starsi_reference.html`

## Aktualizace referencí

Po novém exportu z databáze nahraďte oba XML soubory a spusťte:

```bash
python3 generuj_reference.py
```

Potřebuje jen Python 3 (žádné další balíčky). Sektor (Energetika, Finance…) se přiřazuje podle názvu zákazníka v seznamu `SEKTORY` ve skriptu. Zákazník bez sektoru se vypíše jako upozornění.

## Lokální náhled

```bash
python3 -m http.server 8000 --directory NEW
```

a otevřít http://localhost:8000.
