# Matris

**Every letter a code.**

![Matris](documentation/matris.png)

Matris frames every letter like a DataMatrix code, the little square barcode printed on medicine boxes, electronic parts and parcel labels. Each character sits in its own symbol: a solid L-shaped finder runs along the left and bottom edges, and a clock track of alternating modules runs along the top and right, just as in a real DataMatrix. The letters inside share the skeleton of [Modul](https://github.com/serkankosemek-maker/modul).

![Matris and Matris Kod](documentation/matris-family.png)

## Family

| Family | Inside the frame |
|---|---|
| **Matris** | the frame and the letter |
| **Matris Kod** | the empty modules around the letter fill with data dots; every character has four coded versions, and the `calt` feature changes them as you type, so two neighbouring letters never carry the same code |

The codes cannot be scanned: Matris is a typeface that looks like a code, not a barcode generator.

![In use](documentation/matris-text.png)

## Specs

- 1 module = 90 units of a 2048-unit em; the frame is 22 modules tall; default line height 1.25 em
- A display face for labels, lot and serial numbers, packaging and posters; best at 24 px and larger
- Latin: Turkish and all Western, Central and Eastern European alphabets (GF Latin Core), 361 characters plus 14 combining marks
- OpenType: `ccmp`, `mark`, `mkmk`; Matris Kod also `calt` (four coded versions per character)

## Building

The letters are defined pixel by pixel in Python (`sources/glifler.py`, `sources/genis.py`) and shared with Modul. `sources/matris.py` builds the frame around every letter and, for Matris Kod, places the data dots with a fixed random seed, so every build gives byte-identical fonts.

```
cd sources
pip install -r requirements.txt
python matris.py ../fonts   # writes fonts/ttf and fonts/woff2
```

### UFO sources

`sources/ufo/` holds editable UFO sources for all 2 fonts, for font editors and for the Google Fonts toolchain. They are generated from the Python sources by `sources/ufo.py`, which runs the build and exports every font with its exact OpenType feature code (`features.fea`), so the two never drift apart. Built with fontmake or gftools, the UFOs give the same glyphs, metrics, features and shaping as the Python build.

```
cd sources
python ufo.py ../fonts          # rebuilds the fonts and regenerates the UFO sources
gftools builder config.yaml     # builds the fonts from the UFO sources (Google Fonts toolchain)
```

## License

Copyright 2026 The Matris Project Authors. This Font Software is licensed under the SIL Open Font License, Version 1.1 (see `OFL.txt`). The license is also available with a FAQ at https://openfontlicense.org

## Author

Serkan KÖSEMEK, Istanbul. More: [barkodyap.com/font](https://barkodyap.com/font)

---

**Türkçe:** Matris'te her harf bir DataMatrix kodu gibi çerçevelenir: sol ve altta bulucu "L", üst ve sağda saat izi. Matris Kod'da harfin çevresindeki boş modüller veri noktalarıyla dolar ve yazdıkça değişir. Ücretsizdir; SIL Open Font License 1.1 ile kişisel ve ticari işlerde kullanılabilir, değiştirilebilir ve dağıtılabilir.
