Kljukovina narrow gauge pack 1
=======================

Version 1
GRF ID: KNG1
Author: DatLima25 (langu)
Source: https://github.com/DatLima25/kljukovina-narrow-gauge


About
-----
Some of the 750 mm narrow gauge locomotives and wagons widely used in
Kljukovina.


Requirements
------------
- OpenTTD 14 or newer (also works in JGR's Patch Pack)
- Recommended: SETS: Narrow gauge (by Brickblock1), available from the
  in-game Online Content. It provides the narrow gauge track.

Track compatibility: the trains use the first of these track types that is
available in the game: 7AAN (750 mm), NAAN (narrow gauge, Standardized
Railtype Scheme), NGRL (legacy narrow gauge). If no narrow gauge track set
is loaded, they fall back to normal rail and run alongside standard gauge
trains.


Vehicles
--------
Locomotives
  VL-7 two-speed geared locomotive (steam)   from 1920
      Seven-axle two-speed locomotive built for mountain routes
  NOL-4 (Series 740) B'B' (diesel)                        from 1965
      Modern diesel, faster and more powerful but with lower tractive effort

Wagons (all from 1895)
  Open Wagon       Bulk and piece goods (coal, ore, grain, wood, steel,
                   livestock, ...). Shows a tarpaulin when loaded.
  Covered Van      Goods, mail, valuables, food, fruit, ...
  Tank Wagon       All liquids (oil, water, rubber, ...)
  Passenger Coach  Passengers.

All vehicles are available in every climate.


Cargo
-----
Wagons choose cargo by cargo class rather than by specific cargo, so they
work with the default cargoes in every climate and with industry sets such
as FIRS: every cargo has at least one wagon that can carry it.


More vehicles may be added in the future.


Building from source
--------------------
Needs NML (pip install nml) and the C preprocessor (cpp, part of gcc).

    cpp -P ng750.nml -o build.nml
    nmlc -c --grf kljukovina.grf build.nml

Vehicle lengths are set in the #define LEN_... lines at the top of
ng750.nml. tools/make_placeholders.py draws placeholder sprites for any
missing graphics files.


Credits
-------
- Graphics and code: DatLima25
- Compiled with NML


License
-------
Copyright (C) 2026 DatLima25

This NewGRF is free software; you can redistribute it and/or modify it
under the terms of the GNU General Public License version 2, as published
by the Free Software Foundation. It is distributed in the hope that it will
be useful, but WITHOUT ANY WARRANTY. See license.txt for the full text.
