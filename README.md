# Herculaneum stacks: layer by layer, laid flat, with ink

In December 2026 the Vesuvius Challenge published scans of seven pieces of carbonised papyrus that were new to its data. They look like flat blocks, about
a centimetre thick. This repository takes them apart on the computer: every layer gets a number, is laid flat and searched for ink.

The first one, **PHerc. 1756p**, is 46 layers thick, and most of them carry rows of clear letters. Two more are being read now: **cass94snumero**, which turns out to be a roll that was
pressed flat, and **PHerc. 1585p**, the thickest of the three.

**This is a first pass, not finished.** Papyrus is missing where layers are torn or pressed into one, and in places a layer jumps onto its neighbour. Look at the
spot in the scan before you build on it. [How far to trust it](#how-far-to-trust-it) has the numbers.

**[Flip through the layers in your browser](https://andreashad04.github.io/herculaneum-stacks/)** (nothing to install, works on a phone)

[![Three layers of PHerc. 1756p laid flat, with rows of Greek letters](figures/layers_19_20_40.jpg)](https://andreashad04.github.io/herculaneum-stacks/)

*Layers 19, 20 and 40 of PHerc. 1756p. Grey is the papyrus as the scan shows it, black is what the ink model sees. Nothing is retouched.*

| piece | layers | area | size | what is on it |
|---|---|---|---|---|
| [PHerc. 1756p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1756p) | 46 | 308 cm2 | 3.7 cm tall, up to 3.6 cm wide | rows of clear letters on most layers |

![One plane of the scan of PHerc. 1756p, plain and with the 46 layers drawn in](figures/section_1756p.jpg)

*One plane of the scan of PHerc. 1756p (z = 2,600). Above as it is, below with every layer drawn in, neighbours in different colours.*

## What you can do with it

- **Look around.** On the [page](https://andreashad04.github.io/herculaneum-stacks/) all layers of a piece lie side by side. The same spot is
  at the same place in every panel, so the arrow keys flip through the layers. Turn the ink on and off, click a letter to get its place in the
  scan and a link to that exact view, or type a scan coordinate and land on the layer there.
- **Open a layer in VC3D**, or in any tool that takes a published segment. Every folder in `SAMPLE/layers/` is a plain tifxyz on the public volume, in
  full resolution coordinates.
- **Run your own ink model** on surfaces that are already flat, or train on them.
- **Check a trace.** `python locate.py PHerc1756p my_segment` lists the layers a segment lies on, so you see if it changes sheet on the way.
  `python locate.py PHerc1756p 2516 3223 2501` does the same for one point (z y x).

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

- **Against sheets traced by somebody else.** Forrest has published two sets of sheets for this block. None of them went into the count. Of the surface of his pieces
  (2 cm2 and more) that lies on our layers, 89 percent stays on one layer in the first set and 79 percent in the second. The settings of the count were chosen
  on this block with his pieces as the judge, so take these two numbers as the best case.
- **Against the scan alone.** From points on the layers we followed the papyrus through the scan for 0.4 mm, without looking at any layer. Of the 37,655 walks on clear papyrus 92 percent
  end on the layer they started from, 4 percent end on another strand or sheet.
- **Coverage.** 83 percent of the papyrus in the block has a layer within 0.07 mm.
- **Ink** is what a model sees. It is not a reading, it also marks some fibres and cracks.
- **Numbers.** 46 layers, 308 cm2. 91 percent of the surface lies on papyrus, 2.2 percent repeats a sheet that another layer already has.

Found a jump? Open an issue with the place, the next version mends it.

## Files

| path | content |
|---|---|
| `SAMPLE/layers/SAMPLE_l001` ... | one tifxyz a layer, a node every 16 voxels of the public volume |
| `SAMPLE/second_layers/` | smaller pieces where a second sheet carries the number of a layer |
| `SAMPLE/pictures/` | every layer as one picture, papyrus with the ink over it, 32.6 um a pixel |
| `SAMPLE/ink/` | the ink map alone, same size |
| `SAMPLE/layers.csv` | area and height of every layer |
| `SAMPLE/facts.json` | the measurements of this README |
| `locate.py` | which layers a point or a segment lies on |

## Licence and credits

Scripts: MIT. Meshes, ink maps and pictures: CC BY-NC 4.0, because they come from the scans of the Vesuvius Challenge.
Scans: Vesuvius Challenge and EduceLab. Winding surface model v3: Sean Johnson and the Vesuvius Challenge team. Studio ink model: Priyank Aranke.
Forrest's public sheets of the same blocks (community uploads, volcomp) served as an independent check, none of them went into the count. The page uses OpenSeadragon.
