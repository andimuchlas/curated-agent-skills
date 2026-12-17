# Fonts for the Deck Themes

Static TrueType fonts used by the `academic-clean` and `editorial-bold` themes. Install them on every machine that builds, renders, or presents the decks; otherwise PowerPoint and LibreOffice substitute other fonts and line breaks change.

| Family | Files | Used by | License |
| :--- | :--- | :--- | :--- |
| Montserrat | Regular, Bold, Italic, Bold Italic | `academic-clean` headings, `editorial-bold` body | SIL OFL 1.1 (`Montserrat/OFL.txt`) |
| Open Sans | Regular, Bold, Italic, Bold Italic | `academic-clean` body | SIL OFL 1.1 (`OpenSans/OFL.txt`) |
| League Spartan | Regular, Bold | `editorial-bold` headings | SIL OFL 1.1 (`LeagueSpartan/OFL.txt`) |

`mono-minimal` uses Arial and needs nothing installed.

## Source

Static instances (wght 400/700; Open Sans at wdth 100) generated with `fontTools.varLib.instancer` from the variable fonts in the official Google Fonts repository (`github.com/google/fonts`, folders `ofl/montserrat`, `ofl/opensans`, `ofl/leaguespartan`). Static files are used because PowerPoint handles variable fonts poorly (missing weights, synthesized bold). The OFL allows redistribution with the license included; the fonts may not be sold by themselves.

## Install

Linux and macOS:

```bash
bash install_fonts.sh            # copies into ~/.local/share/fonts (Linux) or ~/Library/Fonts (macOS)
fc-list | grep -E "Montserrat|Open Sans|League Spartan"   # Linux: verify
```

Windows: select the `.ttf` files, right-click, **Install for all users** (needed for some apps to see them). Restart PowerPoint afterwards.

## Presenting on Another Computer

- Install the fonts there too, or
- embed them in the deck (PowerPoint for Windows: File > Options > Save > Embed fonts in the file > Embed all characters), or
- present the PDF export, or
- rebuild with the `mono-minimal` theme.
