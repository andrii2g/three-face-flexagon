# Three-Face Flexagon

Turn three short labels into a paper hexagon that reveals a third face when you flex it. The SVG contains the cutout, numbered assembly folds, and a preview of each six-triangle face.

## Generate a sheet

Use Python 3.10 or later. The generator uses only the standard library.

```sh
python flexagon.py "SUN" "MOON" "STAR" -o flexagon.svg
```

Pass exactly three labels of 1–12 printable characters each. Quote labels containing spaces. The labels become faces 1, 2, and 3 in the order you enter them.

Open the SVG in a browser. You can also start with the ready-to-print [SUN, MOON, and STAR sample](examples/sun-moon-star.svg).

## Print, fold, and flex

1. Print one-sided on A4 at **actual size (100%)**. Each triangle edge is 32 mm at that scale. Use scissors and double-sided tape or small loops of ordinary tape.
2. Cut along the solid outline. Follow the four numbered folds on the sheet. Keep tape between the paper layers and clear of the diagonal creases.
3. Check the assembled hexagon. Face 1 should cover one side and face 3 the other, with six matching patches on each side.
4. Pinch three alternating corners and open the center to reveal face 2. If it will not open, flatten the hexagon and rotate it 60° before trying again. Continue flexing until you have seen each complete face at least twice.

## Check the generator

```sh
python -B -m unittest discover -s tests -v
```

The tests check the fold geometry, which patches touch or stay visible after assembly, and how the generator handles labels and builds the flat face previews. The print-and-flex check above verifies the paper toy itself.

The face map and assembly sequence follow figures 1 and 2 in *HackSpace*, issue 51, pages 23–24. Martin Gardner’s article describes how the folds reveal a hidden face. [HackSpace tutorial](https://www.mclibre.org/descargar/docs/revistas/hackspace/hackspace-51-en-202202.pdf#page=23) · [Gardner’s *Flexagons*](https://www.scientificamerican.com/article/flexagons/)
