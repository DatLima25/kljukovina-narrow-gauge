# NG750 – fictional 750 mm narrow gauge trains for OpenTTD

## Build
    pip install nml
    nmlc -c --grf ng750.grf ng750.nml

Copy `ng750.grf` to your OpenTTD `newgrf` folder. In game, load **SETS: Narrow gauge** above it.

## Files
- `ng750.nml` – vehicles and their stats
- `lang/english.lng` – vehicle names
- `gfx/*.png` – sprite sheets (OpenTTD palette, index 0 = transparent, indices 198–205 = company colour, white = guide outside the boxes). Locos and tender: 8 views; symmetric wagons: 4 views.
- `tools/make_placeholders.py` – draws brick placeholders for missing PNGs (never overwrites; `--force` redraws all)

## Vehicle lengths
Set only in the `#define LEN_...` lines at the top of `ng750.nml`. Each must match how long the vehicle is drawn in its PNG.
Needs the C preprocessor (`cpp`, part of gcc), which nmlc runs automatically.

## Track compatibility
`railtypetable { NG750: ["7AAN", "NAAN", "NGRL", "RAIL"] }` – the first label present in the game is used.
