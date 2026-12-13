# Area, parasitics and delay

This page explains the experiment that Lab 03's transistor sizes were chosen for.

Take **the same two transistors**, with the same width, the same length and the same device
flavours, right down to the model name, and draw them twice: once the way the foundry did, packed
to the last 0.005 µm, and once the way you do in Lab 03, with room to move. Because the devices
are identical, any difference between the two cells has to come from the drawing. You run the
comparison in [Lab 05](../labs/lab-05-what-it-costs-overview.md).

![Yours on the left, the foundry's on the right, at the same scale](../assets/img/ad104-magic-side-by-side.png)

*Both cells are one NMOS at W = 0.65 µm and one high-Vt PMOS at W = 1 µm, with L = 0.15 µm for
both. The devices are the same, and yours takes 4.8 times the area.*

## The numbers

Lab 05 runs the extraction and the simulations and prints this table:

| | yours | the foundry's | ratio |
|---|---|---|---|
| cell width | 3.00 µm | 1.38 µm | 2.17 × |
| cell height | 6.00 µm | 2.72 µm | 2.21 × |
| **cell area** | **18.00 µm²** | **3.7536 µm²** | **4.80 ×** |
| NMOS W / L | 0.65 / 0.15 | 0.65 / 0.15 | 1.00 × |
| PMOS W / L | 1 / 0.15 | 1 / 0.15 | 1.00 × |
| NMOS drain junction area | 0.715 µm² | 0.169 µm² | 4.23 × |
| PMOS drain junction area | 1.1 µm² | 0.26 µm² | 4.23 × |
| wiring capacitance on the output (`C` lines) | 0.3035 fF | 0.3889 fF | 0.78 × |
| output node, junctions and gate included | 3.28 fF | 2.082 fF | 1.58 × |
| input node, junctions and gate included | 2.282 fF | 2.191 fF | 1.04 × |
| **FO4 delay, average** | **67.82 ps** | **61.19 ps** | **1.11 ×** |
| **ring-oscillator stage delay** | **43.88 ps** | **34.48 ps** | **1.27 ×** |

The `yours` column is the Lab 03 reference inverter, which Lab 05 measures unless you swap in your
own cell in its optional part. A cell you drew has the same 3.00 × 6.00 µm frame, but its
junction areas and delays are its own, because you chose its shapes.

Look at the two delay rows. The Lab 03 cell is 11 % slower than the foundry's in one test and 27 %
slower in the other, and most of this page is about why the two tests disagree by that much.

## FO4 delay and ring-oscillator delay

A gate's delay is, roughly, how long its transistors take to charge whatever is attached to the
output. That load has two parts:

- **the load you are driving**: the gate capacitance of the cells downstream
- **the load you brought with you**: your own drain junctions and your own wiring, which have to
  be charged whether anything is connected or not

Your layout sets most of the second part, and for a given layout it stays close to a fixed
number of femtofarads. In Lab 05 the cells downstream are copies of the cell under test, so the
layout also sets a little of the first part, through the wiring on each input.

In a **fan-out of 4 (FO4)** test, the output drives four copies of the same cell. The input
capacitance of those four copies dominates the load, and it's nearly the same for both cells:
their gates are identical because W and L are, and only their input wiring differs, which puts
the two input nodes 4 % apart. The Lab 03 cell's output node carries 1.2 fF more than the
foundry's, but against four inputs of about 2.2 fF each that is a small share of the load, so it
comes out 11 % behind.

**A ring oscillator** is a loop in which each stage drives exactly one copy of itself and nothing
else. With only one input downstream, the self-load is a much bigger fraction of the total, and
the Lab 03 cell comes out 27 % behind. Adding the output node and the input node from the table
gives a load 1.30 × the foundry's for the ring and 1.14 × for fan-out 4, close to the two delay
ratios.

> **Layout parasitics act roughly like a fixed extra load, so they're lost in the noise when a
> gate drives something big, and they dominate when it drives something small.**

Most gates in a real chip drive something small, which is why the foundry packs its cells to the
last nanometre even though "it is only a few femtofarads".

## Where the femtofarads come from

Here is part of what `ext2spice cthresh 0` pulls out of each cell:

```
Lab 03 cell, all of it        the foundry's, only the lines on Y
C0 VPWR A    0.10808f         C2 VPB Y     0.01774f
C1 VPWR Y    0.06727f         C5 A Y       0.0476f
C2 A Y       0.02936f         C7 VPWR Y    0.12759f
C3 Y VGND    0.20685f         C9 Y VGND    0.09986f
C4 A VGND    0.27253f         C11 Y VNB    0.0961f
C5 VPWR VGND 1.33952f         ... 15 lines in total
```

(Magic doesn't always write the `C` lines in the same order, so your run may number them
differently, but the values don't change from run to run.)

These capacitors are the **wiring** and the well: between one wire and another, from the wires
down to the substrate and the well (the lines ending in `VNB` and `VPB` in the foundry's list),
and between the well and the substrate. Only the ones on a net that switches cost delay. In an
inverter that means `A` and `Y`. The biggest line in the Lab 03 cell, `VPWR VGND`, is mostly its
n-well against the substrate, and both of its ends sit at a supply voltage.

On the output the Lab 03 cell has *less* of this capacitance than the foundry's: 0.3035 fF
against 0.3889 fF. The foundry packs its output wire 0.17 µm from the wires that tie the sources
to the supplies, and two wires that close together make a capacitor (the `VPWR Y` and `Y VGND`
lines). The Lab 03 cell's output wire is 1.36 µm from them, so its coupling to them is smaller.

What the `C` lines leave out is the **junction capacitance** of the source and drain diffusions.
It lives inside the device model, which computes it from the `ad`, `as`, `pd` and `ps`
parameters, and the Lab 03 cell's values for those are up to 4.23 × the foundry's. Lab 05
simulates each cell's output with the model included and finds 3.28 fF on the Lab 03 cell
against 2.082 fF on the foundry's. Take the `C` lines away and the transistors carry 2.98 fF
against 1.69 fF. Their gates are the same, so that 1.28 fF difference is the drain junctions.

Adding it up:

- On the output, the wiring capacitance is in your favour, by 0.09 fF.
- The junction capacitance is against you, by about 1.28 fF.
- The junction difference is the larger one, so your output node carries 1.58 × the foundry's.

You can't read this off the parasitic netlist, because the junction capacitance isn't in it. You
have to simulate both cells to see the total, which is why Lab 05 runs the simulations.

## Area

18 µm² against 3.75 µm² can sound like an academic difference, but it stops being one when you
multiply it by the number of cells on a chip.

A modest open-source SoC has a few hundred thousand standard cells. At the foundry's density that
comes to about 1.5 mm² of logic, and at yours it's 7 mm². Die cost goes roughly with area, and
yield goes *down* as area goes up, so each finished chip costs several times more and you get fewer
good ones per wafer. That is the whole commercial argument for a standard-cell library, and it's
the reason a library is drawn once, by someone very patient, and then instanced a million times.

## Summary

Your layout is deliberately roomy so that you can draw it by hand in an afternoon, and Lab 05 puts
a price on that choice. These are the points to take away:

1. **Identical transistors don't give identical circuits**, because everything that isn't in the
   schematic is decided by the layout.
2. **The cost of a loose layout is small per gate and very large per chip.**
3. **You can measure it.** Measuring the gap between your cell and the foundry's takes one `make`
   and about 40 seconds, so you don't have to argue about it.
