# Worked example: "humanoid robots"

This runs the whole procedure on the lists in `lists-example/`. The company, **Tidewater Materials**, is made up for this example, and so are its products. The point is the shape of the work, not the chemistry.

The script output below is pasted as printed. If you change the lists, rerun and repaste.

## Check the lists

```
$ python scripts/lookup.py --lists lists-example check
business_lines.csv: 4 rows
application_pages.csv: 10 rows
products.csv: 12 rows
clusters.csv: 7 rows
attribute_tags.csv: 12 rows
problems: 0
broad view possible: True
deep view possible: True
```

## Q1 and Q2 (judgement)

Input read as a **field**. No other reading seems likely.

Parts and what the material must do:

1. Joint gears and bearings: slide with little friction and little wear, stiff but light.
2. Limb shells and frames: stiff but light, in shapes that are hard to mould.
3. Cabling through moving joints: survive being bent again and again, insulate.
4. Hand and skin surfaces: a soft rubber that does not tear, and wipes clean.
5. Actuator lubrication: flow in the cold, protect against wear.

## Q3 and Q4, the broad view

Pages picked by id, one or two per part: AP01 (part 1), AP03 (part 2), AP02 (part 3), AP08 and AP05 (part 4), AP09 and AP10 (part 5).

```
$ python scripts/lookup.py --lists lists-example pages AP01 AP03 AP02 AP08 AP05 AP09 AP10
AP01 Lightweight gears and bearings -> BL1 Engineering Polymers: P101 Glass-fibre polyamide compound; P102 Low-friction PEEK grade
AP03 3D printing powders -> BL1 Engineering Polymers: P104 Polyamide printing powder
AP02 Cable and wire insulation -> BL1 Engineering Polymers: P103 Flexible polyamide elastomer
AP08 Silicone rubber reinforcement -> BL3 Silica and Fillers: P303 Fumed silica for silicone rubber
AP05 Easy-to-clean surfaces -> BL2 Coating Additives: P203 Fluorine-free easy-clean additive
AP09 Gearbox oils -> BL4 Lubricant Additives: P401 Viscosity index improver
AP10 Low-temperature greases -> BL4 Lubricant Additives: P402 Low-temperature grease thickener
lines backed by these pages:
  BL1 Engineering Polymers: AP01, AP03, AP02
  BL2 Coating Additives: AP05
  BL3 Silica and Fillers: AP08
  BL4 Lubricant Additives: AP09, AP10
lines with no page picked: none
```

One more link came to mind and has no page behind it: silica as a reinforcing filler inside the polymer gears of part 1. The three BL3 pages are about tires, battery separators and silicone rubber. None is about engineering plastics. It goes to Band 2.

AP07 (battery separator coatings) was not picked. Robots have batteries, but no part in Q2 is a battery, and adding parts to fit the catalogue would turn the method upside down. It is noted under questions instead.

## Q5 to Q7, the deep view

BL1 has the most Band 1 links (parts 1, 2 and 3), so the deep view is on BL1. The Q2 requirements, as tags: T01, T02, T03 (part 1); T03, T06 (part 2); T04, T05 (part 3); T09, T10, T08 (part 4); T11, T02 (part 5).

```
$ python scripts/lookup.py --lists lists-example clusters --line BL1 T01 T02 T03 T04 T05 T06 T08 T09 T10 T11
C1 Polymers for sliding and load: T01 Low friction without lubricant (differentiated); T02 Wear resistance (commodity); T03 High stiffness at low weight (differentiated) | products: P101, P102
C2 Polymers that bend: T04 Survives repeated bending (differentiated); T05 Electrical insulation (commodity) | products: P103
C3 Printable polymers: T03 High stiffness at low weight (differentiated); T06 Free-form shapes (commodity) | products: P104
clusters hit in BL1: 3 of 3
tags asked for that no cluster in this line carries: T08, T09, T10, T11
matched tags marked differentiated: T01, T03, T04
matched tags marked commodity: T02, T05, T06
matched tags marked unknown: none
```

Breadth: BL1 serves 3 of 5 parts, which is under the default of 4 of 5, so it is not broad across the field. But 3 of its 3 clusters were hit, which is over two thirds, and three clusters are enough to judge. That makes it **broad across the catalogue**: nearly everything BL1 makes matched some tag, so the tags did not single anything out.

## The reading

```
# Reading: humanoid robots

Input read as: field. Other readings: none likely.

## Parts and what the material must do
1. Joint gears and bearings: slide with little friction and little wear, stiff but light.
2. Limb shells and frames: stiff but light, in shapes that are hard to mould.
3. Cabling through moving joints: survive repeated bending, insulate.
4. Hand and skin surfaces: a soft rubber that does not tear, and wipes clean.
5. Actuator lubrication: flow in the cold, protect against wear.

## Broad view
Band 1, backed by the company's pages
- BL1 Engineering Polymers, supplier to the field -> part 1: AP01 Lightweight gears and bearings (P101, P102)
- BL1 Engineering Polymers, supplier to the field -> part 2: AP03 3D printing powders (P104)
- BL1 Engineering Polymers, supplier to the field -> part 3: AP02 Cable and wire insulation (P103)
- BL3 Silica and Fillers, supplier to the field -> part 4: AP08 Silicone rubber reinforcement (P303)
  covers "does not tear", not "wipes clean"
- BL2 Coating Additives, supplier to the field -> part 4: AP05 Easy-to-clean surfaces (P203)
  covers "wipes clean", not "does not tear"
- BL4 Lubricant Additives, supplier to the field -> part 5: AP09 Gearbox oils (P401), AP10 Low-temperature greases (P402)
Band 2, not backed, kept
- BL3 Silica and Fillers, supplier to the field -> part 1: silica can reinforce polymer gears, but no BL3 page in the lists is about engineering plastics.

## Deep view: BL1 Engineering Polymers
Properties called for: T01 Low friction without lubricant, T02 Wear resistance, T03 High stiffness at low weight, T04 Survives repeated bending, T05 Electrical insulation, T06 Free-form shapes. Called for but carried by no BL1 cluster: T08, T09, T10, T11.
Clusters hit: 3 of 3: C1 Polymers for sliding and load (T01, T02, T03), C2 Polymers that bend (T04, T05), C3 Printable polymers (T03, T06).
Differentiated: T01, T03, T04. Commodity: T02, T05, T06. Unknown: none.

## Breadth
Broad across the catalogue: 3 of 5 parts served, 3 of 3 clusters hit.
Narrowest claim worth checking: part 1, joint gears and bearings. It is the only part where two properties the company marks as differentiated (T01 and T03) meet in one cluster (C1, which contains P101 and P102).

## What this evidence cannot show
- The pages say these products are sold for gears, cables and printing. They do not say any of them has been tested in a robot joint.
- Nothing here speaks to volumes. A humanoid robot uses grams of these materials, and the lists have no market sizes.
- The five parts are the model's own breakdown. A robot maker might name different ones, for example the battery.
- BL1 matched on every cluster. That says the line is general-purpose more than it says humanoid robots are special to it.
- T08, T09, T10 and T11 are carried by no BL1 cluster, so parts 4 and 5 were not examined in the deep view at all.

## Questions for a person
- For the BL1 expert: have P101 or P102 been qualified in any small, high-cycle gearbox? That is the closest existing use to a robot joint.
- For the BL3 expert: is silica used in any engineering plastic the company sells? That would settle the Band 2 link.
- The lists have a page on battery separator coatings (AP07) that this reading did not use. Should the battery be a part?

Model-suggested relevance is not technical qualification.
```
