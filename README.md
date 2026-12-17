# Source code and records for Figs. 1–5 and the MIEU-PEO/Li-001 example

This repository accompanies the manuscript *Making polymer–electrolyte interphases of batteries machine-readable: large language models from fragmented evidence to closed-loop discovery* by Tao Li and Kunlei Zhu (Applied Energy, manuscript APEN-D-26-27263). It contains the Python scripts that generate Figs. 1–5 and the graphical abstract, the rendered figures and graphical abstract, the machine-readable record of the worked example MIEU-PEO/Li-001, and the cross-study comparison records of Supplementary Note S3 (Tables S3 and S4).

## Layout

| Path | Content |
|---|---|
| `scripts/figure_1_multiscale_interphase.py` | Fig. 1, continuum-to-molecular scales of the interphase |
| `scripts/figure_2_mieu.py` | Fig. 2, Minimum Interfacial Evidence Unit (MIEU) |
| `scripts/figure_3_lifecycle.py` | Fig. 3, history-dependent interphase states |
| `scripts/figure_4_mechanism.py` | Fig. 4, mechanism-discriminating design |
| `scripts/figure_5_closedloop.py` | Fig. 5, constrained closed-loop discovery |
| `scripts/draw_toc.py` | Graphical abstract, from fragmented evidence to a closed loop through the MIEU and the LLM |
| `figures/` | The rendered outputs of these scripts (PNG 600 dpi, SVG, PDF) and the graphical abstract (`TOC.tif`, 600 dpi) |
| `data/MIEU-PEO_Li-001.json` | Machine-readable record of the worked Li/PEO-LiTFSI example (ref. 31) |
| `data/table_S3_interphase_chemistry_records.csv` | Comparison records for the interphase-chemistry query (Supplementary Table S3) |
| `data/table_S4_dendrite_initiation_records.csv` | Comparison records for the dendrite-initiation query (Supplementary Table S4) |

## Environment

- Python 3.9 or later
- Matplotlib 3.6 or later, NumPy
- Pillow, needed only by the graphical abstract script
- Fonts: the scripts use Arial and fall back to Helvetica, Liberation Sans or DejaVu Sans if Arial is not installed

The scripts were last run with Python 3.10, Matplotlib 3.10 and NumPy 2.2.

## Running the scripts

Each script is self-contained, reads no input file and writes its figure to its own folder by default:

```
python scripts/figure_1_multiscale_interphase.py
python scripts/figure_2_mieu.py
python scripts/figure_3_lifecycle.py
python scripts/figure_4_mechanism.py
python scripts/figure_5_closedloop.py
python scripts/draw_toc.py
```

Each figure script writes `<stem>.svg`, `<stem>.pdf` and a 600 dpi `<stem>.png` next to the script. `draw_toc.py` writes `TOC.png`, `TOC.tif`, `TOC.svg` and `TOC.pdf`. Options shared by the five figure scripts:

```
--outdir DIR                    output folder (default: folder of the script)
--stem NAME                     output file name without extension (default: script name)
--formats svg pdf png tiff      formats to export (default: svg pdf png)
--dpi N                         raster resolution (default: 600)
```

Font sizes in the scripts are given in design units (0.1 mm) relative to a 178 mm wide artwork and converted to points at draw time, so the layout is independent of the output format.

The figures are schematics and proposed workflows. No panel displays measured data; the signatures in Fig. 4 and the readout icons in Fig. 5 are conceptual.

## Records

`data/MIEU-PEO_Li-001.json` is the machine-readable record of the worked example of Table 2 and Fig. 2b, taken from ref. 31 (T. Weintraut et al., *Adv. Mater. Interfaces* 2025, 12, e00392; DOI 10.1002/admi.202500392). The ten top-level keys follow the ten MIEU fields. Values not reported in the source are coded NR. The `provenance.field_anchors` object gives, for each field, the article page of ref. 31 (`e00392`, n of 11), the section and, where applicable, the figure panel; the provenance field itself is anchored by the DOI. The record is provided in this repository only and is not reproduced in the Supplementary Material.

The two CSV files in `data/` reproduce Supplementary Tables S3 and S4: the records retrieved for the interphase-chemistry and dendrite-initiation queries, the field that decides comparability, the comparability decision and the use of each record in the composed answer.

## Licence and citation

No experimental datasets were generated in this work. If you use these scripts or records, please cite the article and the archived release of this repository (Zenodo DOI in the Data Availability Statement of the article).
