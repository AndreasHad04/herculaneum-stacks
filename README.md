# Herculaneum stacks: layer by layer, laid flat, with ink

In December 2026 the Vesuvius Challenge published scans of seven pieces of carbonised papyrus that were new to its data. They look like flat blocks, 5 to
9 mm thick. This repository takes them apart on the computer: every layer gets a number, is laid flat and searched for ink.

**cass94snumero** is 69 layers thick. Ten of its upper 44 layers carry several rows of clear letters, thirteen more carry single words. The upper and the lower part have their writing on
opposite sides, both facing away from the middle of the block. **PHerc. 1756p** has 46 thin layers, about half of them with rows of clear letters.

**This is a first pass, not finished.** Papyrus is missing where layers are torn or pressed into one, and in places a layer jumps onto its neighbour. Look at the
spot in the scan before you build on it. [How far to trust it](#how-far-to-trust-it) has the numbers.

**[Flip through the layers in your browser](https://andreashad04.github.io/herculaneum-stacks/)** (nothing to install, works on a phone)

[![Four layers of cass94snumero laid flat, with rows of Greek letters](figures/cass94_layers.jpg)](https://andreashad04.github.io/herculaneum-stacks/)

*Layers 8, 11, 23 and 39 of the upper part of cass94snumero. Grey is the papyrus as the scan shows it, black is what the ink model sees. Nothing is retouched. The round holes are pinholes.*

| piece | layers | area | size | what is on it |
|---|---|---|---|---|
| [cass94snumero, upper part](https://andreashad04.github.io/herculaneum-stacks/?s=cass94snumero_upper) | 44 | 826 cm2 | 8.6 cm tall, up to 3.6 cm wide | several rows of clear letters on 10 layers, single words on 13 more |
| [cass94snumero, lower part](https://andreashad04.github.io/herculaneum-stacks/?s=cass94snumero_lower) | 25 | 349 cm2 | 8.4 cm tall, up to 3.4 cm wide | rows of letters on layers 7 to 11, clearest on 8 and 11 |
| [PHerc. 1756p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1756p) | 46 | 308 cm2 | 3.7 cm tall, up to 3.6 cm wide | rows of clear letters on about half of the layers |

![One plane of the scan of cass94snumero, plain and with the 69 layers drawn in](figures/section_cass94.jpg)

*One plane of the scan of cass94snumero (z = 5,600). Above as it is, below with every layer drawn in, neighbours in different colours.*

## What you can do with it

- **Look around.** On the [page](https://andreashad04.github.io/herculaneum-stacks/) all layers of a piece lie side by side. The same spot is
  at the same place in every panel, so the arrow keys flip through the layers. Turn the ink on and off, click a letter to get its place in the
  scan and a link to that exact view, or type a scan coordinate and land on the layer there.
- **Open a layer in VC3D**, or in any tool that takes a published segment. Every folder in `SAMPLE/layers/` is a plain tifxyz on the public volume, in
  full resolution coordinates.
- **Run your own ink model** on surfaces that are already flat, or train on them.
- **Check a trace.** `python locate.py cass94snumero_upper my_segment` lists the layers a segment lies on, so you see if it changes sheet on the way.
  `python locate.py cass94snumero_upper 5600 2700 2800` does the same for one point (z y x).

## How it works

The method is the one of [PHerc. 139](https://github.com/AndreasHad04/pherc139-unrolled), made for closed scrolls. A flat block needs two ideas more.

- It is treated as a small piece out of the wall of an enormous roll, with the axis 80 cm away. Every layer of the block then is one turn of that roll, and
  nothing else changes.
- The papyrus of these blocks has split into thin strands, so one sheet often shows up twice, a tenth of a millimetre apart. The count has to allow that: a number that
  comes twice costs little where the two strands lie close together, and much where a full sheet fits between them.

1. **Winding phase.** The public winding surface model v3 runs on the scan in 192 voxel tiles. In every tile its phase is a whole number on each sheet,
   but each tile starts counting anywhere.
2. **One number for every sheet.** All tiles are tied into one count by minimum cuts over the whole graph. Short walks along the papyrus fibres in the scan itself
   vote on which points belong to one sheet. Nobody traced a surface, set a seed or marked a point.
3. **Laying flat.** The sheets are the level sets of that field. The points of one sheet are linked to their neighbours and laid into the plane as rigidly as
   possible. Places stretched more than 1.5 times are cut out, and so is everything that runs through air.
4. **Ink.** The open ink model Studio (the winning model of PHerc. 211, MIT) reads the written face of every layer. It never saw these scans.

The code follows under MIT in January.

## How far to trust it

- **Against sheets traced by somebody else.** Forrest has published sheets for these blocks. None of them went into the count. Of the surface of his pieces (2 cm2 and more) that lies on our
  layers, this much stays on one layer: PHerc. 1756p 89 and 79 percent (two sets), cass94snumero 81 percent in both parts. The settings of the count
  were chosen on PHerc. 1756p with his pieces as the judge, so take its numbers as the best case. The other block was never used for that.
- **Against the scan alone.** From points on the layers we followed the papyrus through the scan for 0.4 mm, without looking at any layer. Of the walks on clear papyrus (37,655, 22,179, 15,487) 92, 88 and 90 percent end on the layer
  they started from (PHerc. 1756p, cass94snumero upper, lower), 4, 7 and 5 percent end on another strand or sheet.
- **Coverage.** 83 percent of the papyrus of PHerc. 1756p, 81 percent of cass94snumero has a layer within 0.07 mm.
- **Doubtful places are marked.** Switch on "Doubtful places" on the page, or use the masks in `SAMPLE/doubt/`. Twelve signs (torn votes, walks that leave, bends, crowding and more) are weighed by a model that learned on one
  block and is used on another. On cass94snumero it marks 12 and 16 percent of the surface. In a marked place our layer and the sheet Forrest traced part about every second time, elsewhere 8 to 9 times in 100.
  It misses more than half of the jumps, so an unmarked place is likely right, not certain.
- **Ink** is what a model sees. It is not a reading, it also marks some fibres and cracks.
- **Numbers.** 115 layers, 1,483 cm2. 88 percent of the surface lies on papyrus, 1.8 percent repeats a sheet that another layer already has.

Found a jump? Open an issue with the place, the next version mends it.

## Files

| path | content |
|---|---|
| `SAMPLE/layers/SAMPLE_l001` ... | one tifxyz a layer, a node every 16 voxels of the public volume. The writing of a layer faces the next higher number |
| `SAMPLE/second_layers/` | smaller pieces where a second sheet carries the number of a layer |
| `SAMPLE/pictures/` | every layer as one picture, papyrus with the ink over it, 32.6 um a pixel |
| `SAMPLE/ink/` | the ink map alone, same size |
| `SAMPLE/layers.csv` | area and height of every layer |
| `SAMPLE/doubt/` | one mask a layer, a pixel for every mesh node, white where the layer may be wrong |
| `SAMPLE/facts.json` | the measurements of this README |
| `locate.py` | which layers a point or a segment lies on |

## Licence and credits

Scripts: MIT. Meshes, ink maps and pictures: CC BY-NC 4.0, because they come from the scans of the Vesuvius Challenge.
Scans: Vesuvius Challenge and EduceLab. Winding surface model v3: Sean Johnson and the Vesuvius Challenge team. Studio ink model: Priyank Aranke.
Forrest's public sheets of the same blocks (community uploads, volcomp) served as an independent check, none of them went into the count. The page uses OpenSeadragon.
