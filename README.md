# AD104-M — Layout

Draw a CMOS inverter as a chip layout in Magic and get it through DRC and LVS,
then place and route four standard cells by hand. Students work in Magic's GUI,
with the mouse, keys, menus and dialogs, and run DRC, extraction and LVS
themselves; each lab's `make` grades the result. This is the Magic version of
AD104. AD104-K, in KLayout, is the version going forward. It is published at
<https://uoftasic.com/ad104-k/>.

**Published at <https://uoftasic.com/ad104-m/>.** Part of the
[UofT ASIC Team](https://uoftasic.com) education materials. Students start at the
Course path on the course home page, which alternates guide pages to read with
labs to do.

| | |
|---|---|
| **Track** | Analog |
| **Prerequisites** | IC101 → AD101 → AD102 → AD103 |
| **Workbench** | `hpretl/iic-osic-tools:2026.11` — Magic 8.3.706, netgen 1.5.332, KLayout 0.30.14, ngspice 47 |
| **Time** | About 20 hours, self-paced |

## Quick start

```bash
. /foss/designs/common/.designinit
mod add ad104-m && mod ad104-m
cd labs/lab-01-open-the-cell && make      # about 1 s, ends in PASS
```

Every lab pins `PDK=sky130A` itself and ships its own `.magicrc`, so `make`
works in a bare container with no environment setup, and every lab ends in
`PASS` or `FAIL` with a reason. IC101 sets up the workbench; Lab 01 loads this
course into it and checks the tool versions.

## Labs

| | | Runs in |
|---|---|---|
| [Lab 01](labs/lab-01-open-the-cell/) | Open a cell you did not draw: DRC, extract and LVS the foundry's own inverter | 1 s |
| [Lab 02](labs/lab-02-break-it-on-purpose/) | Five broken layouts, five real SKY130 rules, one of them invisible | 4 s |
| [Lab 03](labs/lab-03-draw-an-inverter/) | Draw a DRC-clean, LVS-clean CMOS inverter from an empty frame | 1 s |
| [Lab 04](labs/lab-04-buffer-and-and/) | A buffer and an AND gate, out of cells you already have, and an inverter from Magic's device generator | 15 s |
| [Lab 05](labs/lab-05-what-it-costs/) | The Lab 03 reference cell against the foundry's, with parasitics | 40 s |
| [Capstone](labs/capstone-place-and-route/) | Place and route four standard cells, then find $f_{\max}$ | 15 s |

## Repository layout

| Path | |
|---|---|
| `docs/` | the published site, built with Quarto (`docs/_quarto.yml`) |
| `docs/guide/` | guide pages: reading only, no commands to run |
| `docs/labs/` | lab writeups: numbered parts that students work through in the tools |
| `labs/<id>/mag/` | `.mag` layouts: the files you edit |
| `labs/<id>/tcl/` | the Magic scripts `make` runs, written to be readable |
| `labs/<id>/spice/` | schematic netlists for LVS, and testbenches |
| `labs/<id>/src/` | Python checkers and deck generators |
| `labs/<id>/solutions/` | reference layouts, and a README arguing about the decisions in them |
| `labs/<id>/results/` | generated, gitignored |

## Preview the site locally

You need [Quarto](https://quarto.org/docs/get-started/) 1.11:

```bash
quarto preview docs                            # -> http://localhost:4200
quarto render docs --profile pdf --to typst    # whole course as one PDF in docs/_book/
```

## Publishing

GitHub Pages is set to **Source: GitHub Actions**. On every push to `main`
that touches `docs/`, `scripts/check_site.py` or the workflow itself,
`.github/workflows/site.yml` renders the site with
Quarto, renders the course PDF, checks every local link and anchor with
`scripts/check_site.py`, and deploys `docs/_site`, which includes a PDF of
every page.

## Contributing

See [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`AGENTS.md`](AGENTS.md).
Questions: the [team Discord](https://discord.gg/hrJnP5UsGz).

## Licence

[MIT](LICENSE).
