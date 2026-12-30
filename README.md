# PHYLLO

An experiment in opening seven flat blocks of papyrus sheet by sheet on the computer, version 1.3. There are many errors in it.

![Three places in the scan, left as they are, right with the layers as thin dots and the clear faults circled](figures/cross_sections.jpg)

*Three random places of 5 x 2.5 mm, the first one each of PHerc. 1585p, PHerc. 1592p and PHerc. 525. Left the scan, right the same place with every layer as thin dots, blue and green in turn. The circles are clear faults: a layer steps onto the next sheet, runs where there is no papyrus, or its number changes along one sheet. Where a layer runs through a gap for less than 0.15 mm there is no circle. Yellow circles have no doubt mark in this set, the orange ones have. That is 12 of 14 here, over all 28 places it is 106 of 161.*

**Where to start**

- To look for letters: layers 15, 25, 31 and 40 of [PHerc. 525](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc0525) and layers 65 to 88 of [PHerc. 1585p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1585p).
- For sheet labels to train on: [PHerc. 1592p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1592p) and [PHerc. 608p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc0608p) had the fewest clear faults, 15 and 16 in four places. Leave out what the masks mark.
- In the finer scans of 30 December: `python get.py PHerc1585p --new-scan` fetches the layers of a block as meshes in its new scan, for six blocks, see [In the new scans](#in-the-new-scans).
- To test your own unrolling of a flat block: `compare/compare.py` counts on 24 planes of the scan how much of the papyrus your surfaces reach, and `count/faults.csv` has every clear fault with its place.

**What to know before you use it**

- 28 random places of 5 x 2.5 mm were checked line by line on enlarged pictures, twice, and the two passes didn't see each other's marks. 161 clear faults were found, there are probably about 175 or more. Of the 161, 65 are jumps onto the next sheet, 46 are stretches without papyrus, and 50 times the number changes along one sheet. That is about one every 1.3 cm along a line.
- 106 of the 161 carry a doubt mark, 55 do not. A place picked blindly on a line has a mark as near in 22% of the cases. So look at the spot in the scan before you build on it, also where there is no mark.
- The scan test that helped on rolled scrolls sees only 7 of the 65 jumps here, so I did not use it. Where two sheets are pressed together there is no gap to hold on to.
- 93.1 to 96.7 percent of the papyrus of a block has a layer. The rest is torn or pressed into its neighbour.
- Black in the pictures is what an ink model puts out, and the model also marks fibres and cracks. On layers 25 and 31 of PHerc. 525 it is writing: Sean Johnson of the Vesuvius Challenge found it with the page on the morning this version came out and [posted it](https://discord.com/channels/1079907749569237093/1079907750265499772/1586262022155276379). I have not read any of it myself.

**[Look at the layers in your browser](https://andreashad04.github.io/herculaneum-stacks/)** (works on a phone)

## Why

In December 2026 the Vesuvius Challenge published the scans of seven pieces of carbonised papyrus that look like flat blocks, about a centimetre thick. I wanted to know how far a computer gets when it numbers all sheets of such a block at once, with nobody tracing a surface or setting a seed, and where that breaks. (Phyllo is Greek for a leaf.)

## What I tried

1. **Winding phase.** The public winding surface model v3 runs on the scan in tiles of 192 voxels. Inside a tile its phase is a whole number on every sheet, but every tile starts counting anywhere.
2. **One number for every sheet.** A flat block is treated as a small piece out of the wall of an enormous roll, so what I made for closed scrolls runs on it. All tiles are tied into one count. Short walks along the papyrus fibres in the scan vote on which points belong to one sheet. In five of the seven blocks (PHerc. 1756p, PHerc. 1585p, cass94snumero, PHerc. 525 and PHerc. 1592p) a small net of mine votes too, on pairs of points across a hole. It learned from surfaces that Forrest published of the first three, and it never voted in a block it had learned from.
3. **Laying flat.** The points of one sheet are linked to their neighbours and laid into the plane as rigidly as possible. Then come steps that take out air and the sample holder, let the rims grow on as far as the papyrus does, and cut a place out where it lies nearer to a neighbouring sheet.
4. **Doubt marks.** They have two sources. The winding model reads every block once more, on tiles shifted by half a step and turned by half a turn, which no step before had used, and the mask says 255 where it puts a layer on another sheet. A test of the scan alone looks for places where a layer crosses a gap or runs through air, there the mask says 200. How well both work stands under [How I measured](#how-i-measured).
5. **Ink.** The open ink model Studio reads every layer from the side that carries the marks. In some blocks that side changes from layer to layer, `layers.csv` names it. The model never saw these scans.

The code follows under MIT in January.

## What came out

560 layers in 4,257 pieces, 9,906 cm2 together. Every piece is a flat mesh with an ink map and a mask. For the most part the lines follow the sheets.

| block | layers | area | papyrus with a layer | clear faults found | what the ink model shows |
|---|---|---|---|---|---|
| [PHerc. 1585p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1585p) | 86 | 1,824 cm2 | 96.7 percent | 21 in 4 places, 10 with a mark | rows of marks the size of letters on most layers, clearest on layers 65 to 88 |
| [PHerc. 1592p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1592p) | 106 | 2,781 cm2 | 94.2 percent | 15 in 4 places, 11 with a mark | rows of marks the size of letters between layers 8 and 31, clearest on 11, 27 and 31, dark patches further in |
| [PHerc. 525](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc0525) | 79 | 1,856 cm2 | 96.1 percent | 30 in 4 places, 25 with a mark | rows of slanted marks from layer 13 to 42, clearest on 15, 25, 31 and 40, single strokes further in |
| [cass94snumero, upper part](https://andreashad04.github.io/herculaneum-stacks/?s=cass94snumero_upper) | 54 | 1,053 cm2 | 93.2 percent of the whole block | 9 in 2 places, 7 with a mark | rows of marks the size of letters on most layers |
| [cass94snumero, lower part](https://andreashad04.github.io/herculaneum-stacks/?s=cass94snumero_lower) | 26 | 285 cm2 | 93.2 percent of the whole block | 10 in 2 places, 7 with a mark | rows of marks the size of letters on layers 1 to 14, only small pieces after that |
| [PHerc. 1756p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1756p) | 51 | 329 cm2 | 93.1 percent | 32 in 4 places, 25 with a mark | rows of marks the size of letters on most layers, large ones on 51 to 53 |
| [PHerc. 1482p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc1482p) | 78 | 849 cm2 | 96.0 percent | 28 in 4 places, 13 with a mark | only dark bands along the fibres |
| [PHerc. 608p](https://andreashad04.github.io/herculaneum-stacks/?s=PHerc0608p) | 80 | 930 cm2 | 95.7 percent | 16 in 4 places, 8 with a mark | only dark patches along the fibres |

*Papyrus with a layer: a layer within 0.075 mm, counted on 24 planes a block, with most of the sample holder masked out. Clear faults: found in random places of 5 x 2.5 mm. With a mark: a doubt mark of this set lies within 0.25 mm.*

[![Six layers of PHerc. 1585p laid flat](figures/p1585_layers.jpg)](https://andreashad04.github.io/herculaneum-stacks/)

*Six layers of PHerc. 1585p. Grey is the papyrus as the scan shows it, black is what the ink model puts out. Nothing is retouched. White holes are places without a layer.*

[![Four layers of PHerc. 525 laid flat](figures/p0525_layers.jpg)](https://andreashad04.github.io/herculaneum-stacks/)

*Four layers of PHerc. 525 with marks up to about 7 mm tall.*

## In the new scans

On 30 December 2026 the Vesuvius Challenge published finer scans of six of these blocks. The layers now lie in those scans too, with the same shapes, numbers and faults as before. Five of the new scans hold 97 percent or more of the area of the layers. The one of PHerc. 1482p holds only a part of the block, 41 percent of that area, and outside of it the meshes are -1.

| block | new scan | voxel | left over | places | off in depth |
|---|---|---|---|---|---|
| PHerc. 1585p | 20261230010755 | 2.396 µm | 3.4 µm | 21 | 4 µm |
| PHerc. 1592p | 20261230102712 | 2.396 µm | 4.3 µm | 21 | 8 µm |
| PHerc. 525 | 20261230013028 | 2.396 µm | 4.6 µm | 26 | 4 µm |
| PHerc. 1756p | 20261229130902 | 2.396 µm | 2.0 µm | 25 | 4 µm |
| PHerc. 1482p | 20261229170203 | 1.706 µm | 4.0 µm | 11 | 4 µm |
| PHerc. 608p | 20261230001235 | 2.396 µm | 2.5 µm | 20 | 4 µm |

*Left over: one matrix leads from the old scan to the new one, and this is the median distance it leaves at cubes of 0.46 mm that were looked for in the new scan. Off in depth: at places of 3 x 3 mm on layers all through the block both scans were cut out along the same nodes and laid over each other, and this is the most that the papyrus of the new scan lies higher or lower.*

- **Meshes.** `python get.py PHerc1585p --new-scan`, a node at the same place of the papyrus as in `SAMPLE/layers/`, in full resolution voxels of the new scan. In VC3D the folder `layers` comes in with File, Stores, Import from Folder.
- **Your own points.** [transforms/](transforms/) has a small file for each block with the matrix from the old scan to the new one and back. A click on the [page](https://andreashad04.github.io/herculaneum-stacks/) shows a place in both scans.
- **PHerc. 608p and PHerc. 1482p.** The ink models show no letters there in the new scans either. Reader V3 and KALAMOS S read all 80 layers of PHerc. 608p and five of PHerc. 1482p, and what they mark are patches and bands along the fibres.

Ink maps of the new scans are not in this version.

## Where it fails

- **Jumps.** 65 of the 161 clear faults. A layer steps onto the next sheet and goes on as if nothing had happened. It happens most where sheets are pressed together or torn and there is no gap to hold on to. 47 of these 65 carry a doubt mark.
- **No papyrus.** 46 times a layer runs through a gap or past the end of its sheet. 40 of the 46 carry a mark. In PHerc. 1592p some second pieces (41u, 41v, 42u) lie on mineral grains in a gap.
- **Number changes.** 50 times the number changes along one sheet, mostly at a tear: the sheet ends there and goes on behind it under another number. 12 of these are in PHerc. 608p, which is pressed so hard that the scan hardly shows a gap. In PHerc. 1482p and in the upper part of cass94snumero some numbers are out of order from top to bottom. 19 of the 50 carry a mark.
- **Second pieces.** A letter behind the number (33t, 33u) only says that a piece did not hang together with the largest one. Such pieces can lie on another sheet.
- **Ink.** Ink of the next sheet can show through where two sheets touch. In PHerc. 1482p and PHerc. 608p the ink model shows nothing but bands and patches along the fibres, so there I do not know which side is written.
- **Missing papyrus.** Most of it lies in folds and in places where sheets are pressed into one.
- **The sample holder.** In the scan it is as bright as papyrus, and some layers had run on onto it at their rim. After the count all layers and second pieces were checked for it: 57 pieces lay on it and are out, five of them the main piece of a layer, 275 more were cut back to the papyrus, 34 cm2 together. Four numbers, layer 2 of PHerc. 1756p, 5 of PHerc. 608p, 105 of PHerc. 1592p and 26 of the lower part of cass94snumero, have only second pieces now. About 1 cm2 of the holder may still be in, in narrow strips.

Every one of the 161 clear faults stands in [count/faults.csv](count/faults.csv) with its place in the scan. If you see another one, an issue with the coordinate helps.

## How I measured

- **Two passes that didn't see each other's marks.** The seed (2313766402) was written down before the draw and no place was drawn again. Every place was cut into three pictures, 84 in all, enlarged, with the layers drawn in thinly, and every line was followed from end to end, 230 cm together. The first count has 103 faults, the second one 104, both have 56, together 151. The marks of either pass were closed with a hash (sha256 8ffc2674289c23a2 and 127a149cbe0fdeb1) before a doubt mark or a number of mine was laid beside them. What only one pass had was checked once more, 25 of 127 such marks did not hold or named a spot twice, and they are not counted. A script that looks for line ends where another number goes on found 10 number changes more, each one was checked in the scan. Places, marks and faults lie in [count/](count/).
- **How many there are.** When two passes that don't see each other's marks find n1 and n2 faults and share m of them, there are about n1 x n2 / m. For jumps and stretches without papyrus that is 67 x 99 / 55, about 121. Of the number changes the first look found 36, the script 33, and 22 are in both, so there are about 54. Together about 175, with a standard error of 6, or 7.6 on 10 cm of line. That is a lower limit: what is hard to see is missed by both.
- **The doubt marks against the count.** A mark counts when it lies within 0.25 mm of the fault on the same layer. That holds for 106 of 161, and for a place picked blindly on a line in 22% of the cases. But I had set the limits of the scan test on these places. On 8 more places, drawn later (seed 3751232776, sha256 fb17b99fc99c75e4) and checked once, 25 of 40 faults carry a mark. The marks cover 14 percent of the whole surface.
- **The winding model alone.** On its second reading 96.9 percent of the surface lies on its sheet and 3.1 percent on another one. The count shows how little that proves: its own marks lie at 24 of the 161 clear faults, a place picked blindly has one in 6% of the cases. Where the model takes two pressed sheets for one, it cannot see that a layer changes between them.
- **Holder or papyrus.** Papyrus has fibres, the holder has none. Every piece was read in patches of 0.2 mm, every 0.4 mm, and a patch counts as holder when the bright half of its grey values is even, or when it lies on the ragged outer face where the published scan ends. All 369 pieces with such patches were checked one by one on enlarged pictures. 37 of them were papyrus or mineral and stayed as they were. Three of the 161 faults went out with the holder, `cut_out_since` in the list says which.
- **Against surfaces of others.** Forrest and Qual have published surfaces of some of these blocks. Two places on one of their surfaces should lie on one layer here. That holds for 78 to 91 percent of the area, depending on the block (PHerc. 1585p 80, PHerc. 1592p 89, PHerc. 525 89, cass94snumero 86 and 90, PHerc. 1756p 78 and 91, PHerc. 1482p 84). The rest is a fault on one of the two sides. Of PHerc. 608p I know no other surfaces that follow single sheets.
- **Pictures against meshes.** Every picture of the release was laid beside the scan, read at the nodes of its mesh. 560 of 560 layers and 3,696 of 3,696 second pieces fit best where they lie, one scrap is too small to test.

## What did not work

- **The scan test that helped on rolled scrolls.** It measures how far each step of a mesh goes across the layers of the scan. In these blocks the direction of the layers is too noisy for it. With a limit of 6 voxels, about half a sheet, it saw 7 of the 65 jumps and raised 1,421 alarms where no fault had been found. With 10 voxels it saw 1.
- **Cutting the sheets at the finds of the other scan test.** Where the gap lies above a layer and a few voxels further on below it, the layer has crossed it. On trial I cut the sheets there and where they run through air. On the 8 more places that took out 13 of 40 faults: 3 of 7 jumps, 10 of 20 stretches without papyrus, none of the 13 number changes. It cost 2.9 percent of the area. Of 42 finds picked at random where nothing had been marked before, 28 were right, the others hit good papyrus or could not be told. So the sheets stay whole and the finds only stand in the masks.
- **Pulling every node onto the sheet that the winding model sees.** By the model's own count the jumps in cass94snumero fell from 0.21 to 0.06 cm of line per cm2. The scan said the opposite: at 100 places where the two versions part, the new surface ran through the darker gap at 67, the old one at 19.
- **Moving every node to the middle of its sheet at the end.** In cass94snumero it put a little more of the surface onto papyrus (90.7 in place of 90.3 percent) and made more jumps by the count of the winding model (0.30 in place of 0.25 cm per cm2).

## Next step

Joining the numbers across a tear. Where a sheet ends and goes on behind the tear at the same height and in the same direction under another number, the two can be made one. A script finds 33 of the 50 number changes in the count, so most of them can be found by a program. But one number that moves takes all sheets behind that tear with it, so a block needs a new count and a new check after it. That is not in this version.

## Thanks

- **Forrest** published surfaces of six of these blocks and **Qual** of two ([Forrest](https://dl.ash2txt.org/community-uploads/forrest/), [Qual](https://dl.ash2txt.org/community-uploads/)). Laid over my layers on the same planes they showed me many places where mine jump, and Forrest's surfaces taught the small net of step 2. They are a good second look at any sheet you want to build on. [Here you can slide one set over the other](https://andreashad04.github.io/herculaneum-stacks/compare/).
- **Qual** pointed at the jumps in version 1.1. That is why the blocks were read a second time for the doubt marks of this version and its faults were counted.
- **EconLearn** laid evenly spaced surfaces through PHerc. 1482p and PHerc. 608p ([repository](https://github.com/EconLearn/pherc-fragment-surfaces)) and asked about one dark mark in PHerc. 1482p. It lies on one sheet, layer 49, and is 4 mm wide ([picture](figures/mark_1482p.jpg)). It stands alone there, its strokes run along the fibres, and the same layer has more dark patches without any shape. So I would not call it writing.

## Use it

- **Browser.** On the [page](https://andreashad04.github.io/herculaneum-stacks/) all layers of a block lie side by side, the same spot at the same place in every panel, and the arrow keys flip through them. A click gives the place in the scan with a link to that exact view.
- **One block.** `python get.py` lists the blocks with their size, `python get.py PHerc1756p` fetches one, checks it and unpacks it here. It needs nothing but Python. Every folder in `SAMPLE/layers/` is a plain tifxyz in full resolution voxels of the public volume.
- **The new scans.** `python get.py SAMPLE --new-scan` fetches the meshes for the finer scan, see [above](#in-the-new-scans).
- **VC3D.** `python get.py SAMPLE --vc3d`, then open `SAMPLE.vcproj`. Every layer is there by its number, on the public scan. Tested with the VC3D build of 24 November.
- **Training.** The masks in `SAMPLE/winding/` say where the winding model or the scan test doubts a layer. They miss most of the wrong numbers, and some of them lie on good papyrus.
- **Your own trace.** `python locate.py PHerc1756p my_segment` lists the layers a segment lies on. `python compare/compare.py PHerc1756p mine=path/to/my_sheets` counts on planes of the scan how much of the papyrus a set of surfaces reaches.

## Files

The repository holds the tables and the scripts. The sheets with ink, masks and pictures lie in [release 1.2](https://github.com/AndreasHad04/herculaneum-stacks/releases/tag/v1.2), the meshes for the new scans in [release 1.3](https://github.com/AndreasHad04/herculaneum-stacks/releases/tag/v1.3), one archive a block.

| path | content |
|---|---|
| `SAMPLE/layers/SAMPLE_l001` ... | one tifxyz a layer, a node every 8 voxels of the public volume |
| `SAMPLE/second_layers/` | pieces that do not hang together with the largest part of a layer, or a second sheet with the same number. A node every 8 voxels, in some pieces every 4, `meta.json` says which |
| `SAMPLE/winding/`, `SAMPLE/winding.json` | the doubt marks, a pixel for every second node of the mesh. 255 is on another sheet by the winding model, 200 is doubted by the scan test, 120 could not be judged by the model. The same as shares for every layer |
| `SAMPLE/pictures/`, `SAMPLE/ink/` | every piece as a picture, papyrus with the ink over it, and the ink alone, 32.6 um a pixel. Scraps under 2 mm2 are too small for the ink model, their ink picture is empty |
| `SAMPLE/layers.csv`, `SAMPLE/facts.json` | area, height and side of every layer, and the numbers of this page |
| `SAMPLE_vc3d.zip` (release 1.2) | the same layers as a VC3D project, one file to open |
| `SAMPLE_2.396um_meshes.zip`, `PHerc1482p_1.706um_meshes.zip` (release 1.3) | `layers/` and `second_layers/` as tifxyz in the new scan, rounded to 1/16 voxel, and `transform.json` |
| `transforms/` | the matrices between the old and the new scans, one file a block |
| `blocks.json` | size and sha256 of every archive |
| `SAMPLE/from_v11.csv` | the new number of every layer of version 1.1, for the blocks that were in it |
| `count/` | the count of faults: how it was done, the places, the marks of both passes, and the lists of the clear faults with coordinates |
| `compare/`, `locate.py` | the two scripts above and the planes of the scan they need |

## New since version 1.2

The layers of six blocks as meshes in the finer scans of 30 December, the matrices, and a page that shows the papyrus in its browns and every place in both scans. Shapes, numbers, masks and ink maps are those of version 1.2.

## New since version 1.1

Four more blocks, ink on every piece, new doubt marks in place of the learned ones, VC3D projects, and new layer numbers (`from_v11.csv`). The meshes of version 1.1 stay under their tag.

Two things in my entries of 24 December were wrong. They said that none of the sheets traced by others went into the count. In fact a small net of mine votes where the count has to cross a hole, and it had learned from surfaces that Forrest published. And they said that 0.2 percent of PHerc. 1756p is drawn twice, with numbers of the same kind for the sheets of two others. That test only counts surfaces closer than 0.05 mm. It cannot tell two sheets pressed together from one sheet drawn twice, so I took those numbers back.

**What stays.** The files of version 1.2 stay under their tag and are not replaced. When a later version gives a layer another number, a table from the old to the new numbers comes with it, like `from_v11.csv` now.

**What it ran on.** RTX PRO 6000 cards, for the winding model and for the ink.

## Licence and credits

Scripts: MIT. Meshes, masks, ink maps and pictures: CC BY-NC 4.0, because they come from the scans of the Vesuvius Challenge.
Scans: Vesuvius Challenge and EduceLab. Winding surface model v3: Sean Johnson and the Vesuvius Challenge team. Studio ink model: Priyank Aranke (code MIT, weights CC BY-NC 4.0). The page uses OpenSeadragon.
