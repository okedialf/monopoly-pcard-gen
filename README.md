<p align="center"><img src="icon.svg" height="64"></p>
<h1 align="center">Property Card Generator</h1>

This is a script to batch generate property cards for customised Monopoly
games.

This has been a one-off project for me, but contributions are welcome to
improve the code and make it more accessible for others.

## Running

Clone the repo, create a virtual environment (if you'd like), install [Pillow],
and generate the cards.

```bash
# clone the repo
git clone https://github.com/itisrazza/monopoly-pcard-gen

# create a virtual environment (optional)
/path/to/python -m venv .venv
source ./.venv/bin/activate

# install Pillow
pip install Pillow

# generate the images (default: UK edition into output/)
python generate.py

# or generate the Las Vegas edition into output/las-vegas/
python generate.py --edition las-vegas

# or the classic 1997/2000s Las Vegas edition (Stratosphere, Bally's, Flamingo, Luxor, Circus Circus)
python generate.py --edition las-vegas-classic

# or point to a custom data directory
python generate.py --data-dir path/to/edition --output-dir path/to/output
```

[Pillow]: https://pillow.readthedocs.io/

Properties are read in from [`properties.csv`](properties.csv), stations from [`stations.csv`](stations.csv), utilities from [`utilities.csv`](utilities.csv), and Chance / Community Chest decks from [`chance.csv`](chance.csv) and [`community_chest.csv`](community_chest.csv), with images read in from the [`images`](images) folder, and the results will be dropped into the [`output`](output) folder.

You should now have property cards like these:

<img src="output/A1-A.png" height="256"> <img src="output/A1-B.png" height="256">
<img src="output/B1-A.png" height="256"> <img src="output/B1-B.png" height="256">
<img src="output/C1-A.png" height="256"> <img src="output/C1-B.png" height="256">
<img src="output/D1-A.png" height="256"> <img src="output/D1-B.png" height="256">

## Details

The template for the [front](front.png) and [back](back.png) are in the root folder, with the fonts.

### properties.csv

| Column                               |
|--------------------------------------|
| Property group (first of group only) |
| Property name                        |
| Rent                                 |
| Rent, with colour set                |
| Rent, with 1 house                   |
| Rent, with 2 houses                  |
| Rent, with 3 houses                  |
| Rent, with 4 houses                  |
| Rent, with hotel                     |
| House cost                           |
| Hotel cost                           |
| Mortgage value                       |
| Mortgage repayment                   |

Each property colour is given a letter in the order they are on the board starting from GO. A1 to H2.

### stations.csv

`Index,Name,Rent 1,Rent 2,Rent 3,Rent 4,Mortgage,Repayment` (e.g. `S1`–`S4`, with header images `images/S1.png`–`images/S4.png`).

### utilities.csv

`Index,Name,One Utility Multiplier,Both Utilities Multiplier,Mortgage,Repayment` (e.g. `U1`–`U2`, with header images `images/U1.png`–`images/U2.png`).

### chance.csv & community_chest.csv

`Index,Text` (e.g. `CH1`–`CH16` and `CC1`–`CC16`).

### Editions & `edition.json`

Built-in presets live in `editions/<name>/` (e.g. [`editions/las-vegas/`](editions/las-vegas) and [`editions/las-vegas-classic/`](editions/las-vegas-classic)). An optional `edition.json` in the data directory can customise labels and deck styles (e.g. `station_plural`, `decks.chance`, `decks.community_chest`), and an optional `images/` subfolder overrides root `images/`.

## Licence

> [Monopoly Property Card Generator by Raresh Nistor](https://github.com/itisrazza/monopoly-pcard-gen) is marked with [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0?ref=chooser-v1)
>
> By marking the work with a CC0 public domain dedication, the creator is giving up their copyright and allowing reusers to distribute, remix, adapt, and build upon the material in any medium or format, even for commercial purposes.

Assets used in this work fall under their own licences and what not:

- [Inter](https://rsms.me/inter/) and [Lora](https://github.com/cyrealtype/Lora-Cyrillic) typefaces are licensed under [OFL 1.1](LICENCE.OFL).
- Property names in `properties.csv` may be trademark of Hasbro.
