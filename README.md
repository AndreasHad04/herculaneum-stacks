# Herculaneum stacks: layer by layer, laid flat, with ink

In December 2026 the Vesuvius Challenge published scans of seven pieces of carbonised papyrus that were new to its data. They look like flat blocks, 5 to
9 mm thick. This repository takes them apart on the computer: every layer gets a number, is laid flat and searched for ink.

**PHerc. 1585p** is the richest: 75 layers, about 40 of them with rows of letters, whole columns of text on layers 58 to 75.
**cass94snumero** is 69 layers thick. Ten of its upper 44 layers carry several rows of clear letters, thirteen more carry single words. The upper and the lower part have their writing on
opposite sides, both facing away from the middle of the block. **PHerc. 1756p** has 46 thin layers, about half of them with rows of clear letters.

**This is a first pass, not finished.** Papyrus is missing where layers are torn or pressed into one, and in places a layer jumps onto its neighbour. Look at the
spot in the scan before you build on it. [How far to trust it](#how-far-to-trust-it) has the numbers.

**[Flip through the layers in your browser](https://andreashad04.github.io/herculaneum-stacks/)** (nothing to install, works on a phone)

[![Six layers of PHerc. 1585p laid flat, with rows of Greek letters](figures/p1585_layers.jpg)](https://andreashad04.github.io/herculaneum-stacks/)

*Layers 62, 66, 68, 71, 73 and 75 of PHerc. 1585p. Grey is the papyrus as the scan shows it, black is what the ink model sees. Nothing is retouched. White holes are places we left out, the layer is torn or not sure there.*

https://github.com/user-attachments/assets/14f86991-f64e-43fc-96f5-8d97755d56cd

*PHerc. 1585p comes apart, sheet by sheet. Every sheet is a mesh of this repository. [Larger, and in 4K](https://andreashad04.github.io/herculaneum-stacks/film/)*

| piece | layers | area | size | what is on it |
|---|---|---|---|---|
| [PHerc. 1585p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1585p) | 75 | 1,538 cm2 | 6.7 cm tall, up to 6 cm wide | rows of letters on about 40 layers, whole columns on layers 58 to 75 |
| [cass94snumero, upper part](https://andreashad04.github.io/herculaneum-stacks/?s=cass94snumero_upper) | 44 | 826 cm2 | 8.6 cm tall, up to 3.6 cm wide | several rows of clear letters on 10 layers, single words on 13 more |
| [cass94snumero, lower part](https://andreashad04.github.io/herculaneum-stacks/?s=cass94snumero_lower) | 25 | 349 cm2 | 8.4 cm tall, up to 3.4 cm wide | rows of letters on layers 7 to 11, clearest on 8 and 11 |
| [PHerc. 1756p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1756p) | 46 | 308 cm2 | 3.7 cm tall, up to 3.6 cm wide | rows of clear letters on about half of the layers |

![One plane of the scan of PHerc. 1585p, plain and with the 75 layers drawn in](figures/section_1585p.jpg)

*One plane of the scan of PHerc. 1585p (z = 5,200). Above as it is, below with every layer drawn in, neighbours in different colours.*

![Four layers of cass94snumero laid flat, with rows of Greek letters](figures/cass94_layers.jpg)

*Layers 8, 11, 23 and 39 of the upper part of cass94snumero.*

## What you can do with it

- **Look around.** On the [page](https://andreashad04.github.io/herculaneum-stacks/) all layers of a piece lie side by side. The same spot is
  at the same place in every panel, so the arrow keys flip through the layers. Turn the ink on and off, click a letter to get its place in the
  scan and a link to that exact view, or type a scan coordinate and land on the layer there.
- **Judge a surface yourself.** Zoom in and the papyrus comes at the full resolution of the scan, one pixel for every voxel, read exactly on the mesh. Follow
  the fibres: where they all break off along a line, the layer has jumped to another sheet. Two switches paint the doubtful places and the clean parts.
- **Open a layer in VC3D**, or in any tool that takes a published segment. Every folder in `SAMPLE/layers/` is a plain tifxyz on the public volume, in
  full resolution coordinates.
- **Run your own ink model** on surfaces that are already flat, and **train on the clean parts**, see [below](#clean-parts).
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

- **Against sheets traced by somebody else.** Forrest has published sheets for these blocks. None of them went into the count. Of the surface of these pieces (2 cm2 and more) that lies on our
  layers, this much stays on one layer: PHerc. 1756p 89 and 79 percent (two sets), cass94snumero 81 percent in both parts, PHerc. 1585p 83 and 69 percent (two sets). The settings of the count
  were chosen on PHerc. 1756p with these pieces as the judge, so take its numbers as the best case. The other blocks were never used for that.
- **Against the scan alone.** From points on the layers we followed the papyrus through the scan for 0.4 mm, without looking at any layer. Of the walks on clear papyrus (37,655, 22,179, 15,487, 35,769) 92, 88, 90 and 90 percent end on the layer
  they started from (PHerc. 1756p, cass94snumero upper, lower, PHerc. 1585p), 4, 7, 5 and 6 percent end on another strand or sheet.
- **Coverage.** 83 percent of the papyrus of PHerc. 1756p, 81 percent of cass94snumero, 86 percent of PHerc. 1585p has a layer within 0.07 mm.
- **Doubtful places are marked.** Switch on "Doubtful places" on the page, or use the masks in `SAMPLE/doubt/`. Twelve signs (torn votes, walks that leave, bends, crowding and more) are weighed by a model that learned on one
  block and is used on another. On cass94snumero it marks 12 and 16 percent of the surface, on PHerc. 1585p 17. In a marked place our layer and the sheet Forrest traced part about every second time (on PHerc. 1585p 38 times in 100), elsewhere 7 to 9 times in 100.
  It misses more than half of the jumps, so an unmarked place is likely right, not certain.
- **Ink** is what a model sees. It is not a reading, it also marks some fibres and cracks.
- **Numbers.** 190 layers, 3,021 cm2. 91 percent of the surface lies on papyrus, 1.7 percent repeats a sheet that another layer already has.

Found a jump? Open an issue with the place, the next version mends it.

## Clean parts

Nearly every whole layer changes sheet somewhere. That hardly hurts when you look for text, and it spoils a surface or ink model that is trained on it. So the parts that hold in every
check are cut out as segments of their own: **73 segments, 172 cm2**, up to 9.4 cm2 each. They pass two checks that know nothing of each other.

1. **The scan.** Walks along the papyrus pass there and at least four of five stay on the layer. The 40 percent of every block that the doubt model finds most doubtful are out as well (that model learned on another block).
2. **Sheets traced by somebody else.** Forrest's sheets run along every one of these parts, and under 5 percent of their points over it lie on another sheet.

| block | whole layers that a traced sheet leaves | parts after check 1 that one leaves (taken out) | clean parts | points of traced sheets on another sheet |
|---|---|---|---|---|
| PHerc. 1585p | 80 of 85 | 1 of 19 | **18**, 40 cm2 | 0.3 percent |
| cass94snumero, upper part | 44 of 45 | 2 of 22 | **20**, 46 cm2 | 0.8 percent |
| cass94snumero, lower part | 26 of 28 | 5 of 15 | **10**, 33 cm2 | 2.0 percent |
| PHerc. 1756p | 42 of 46 | 0 of 25 | **25**, 54 cm2 | 0.2 percent |

A layer that lies in several parts counts once for every connected part of 1 cm2 or more. The settings were chosen on PHerc. 1756p, the other rows show how they hold elsewhere. The parts have holes and ragged edges, because everything that no walk vouches for is out. This is the small share where everything agrees, it
says little about the rest. On the page the switch "Clean parts" paints them green.

![Four layers of PHerc. 1756p, the clean parts green, the doubtful places orange](figures/trust_1756p.jpg)

*Layers 18, 19, 43 and 44 of PHerc. 1756p. Green passes every check, orange is where the layer may be on the wrong sheet, the rest passed no check and failed none.*

## Next to other work

Qual published 52 sheets of PHerc. 1756p on 19 December ([sandwich-v5](https://dl.ash2txt.org/community-uploads/qual/PHerc1756p/sandwich-v5/), made with the Atlas surface model). Both on the same scan, measured by the same scripts:

| PHerc. 1756p | sandwich-v5 | this repository |
|---|---|---|
| sheets | 52 | 46 |
| surface | 333 cm2 | 308 cm2 |
| papyrus with a sheet within 0.07 mm | 88 percent | 83 percent |
| surface that lies on papyrus | 87 percent | 91 percent |
| surface that repeats a sheet another one already has | 11 percent | 2 percent |
| walks through the scan that end on another sheet | 6.9 percent of 90,879 | 4.2 percent of 108,362 |
| Forrest's pieces that stay on one sheet (two sets) | 86 and 74 percent | 89 and 79 percent |
| sheets that one of Forrest's pieces leaves somewhere | 48 of 51 | 42 of 46 |

![The same plane of the scan plain, with the 52 sheets of sandwich-v5 and with the 46 layers of this repository](figures/compare_1756p.jpg)

*The same plane of the scan (z = 2,700): plain, with the 52 sheets of sandwich-v5, with the 46 layers of this repository.*

The 52 sheets reach more of the block. Our layers stay on one sheet more often and seldom show the same sheet twice. The last three rows lean our way: the count itself takes walks through the scan as votes, and its settings were
chosen on this block with Forrest's pieces as the judge. The rows above them do not.

## Files

| path | content |
|---|---|
| `SAMPLE/layers/SAMPLE_l001` ... | one tifxyz a layer, a node every 16 voxels of the public volume. The writing of a layer faces the next higher number |
| `SAMPLE/second_layers/` | smaller pieces where a second sheet carries the number of a layer |
| `SAMPLE/pictures/` | every layer as one picture, papyrus with the ink over it, 32.6 um a pixel |
| `SAMPLE/ink/` | the ink map alone, same size |
| `SAMPLE/layers.csv` | area and height of every layer |
| `SAMPLE/clean/` | the clean parts as segments of their own (tifxyz `SAMPLE_l017_clean1` ...), and `clean.csv` with the checks of every one |
| `SAMPLE/doubt/` | one mask a layer, a pixel for every mesh node, white where the layer may be wrong |
| `SAMPLE/facts.json` | the measurements of this README |
| `locate.py` | which layers a point or a segment lies on |

Everything in one go: the [release](https://github.com/AndreasHad04/herculaneum-stacks/releases/tag/v1.0) holds one archive for every block, one for all clean parts, and the films in 4K.

## Licence and credits

Scripts: MIT. Meshes, ink maps and pictures: CC BY-NC 4.0, because they come from the scans of the Vesuvius Challenge.
Scans: Vesuvius Challenge and EduceLab. Winding surface model v3: Sean Johnson and the Vesuvius Challenge team. Studio ink model: Priyank Aranke.
Forrest's public sheets of the same blocks (community uploads, volcomp) served as an independent check, none of them went into the count. The page uses OpenSeadragon.
