## How it works

This accelerator runs a 3 × 3 convolution, rectified linear activation (ReLU) and 2 × 2 max pooling on a stream of unsigned pixels and signed weights. The host supplies nine pixel-weight pairs per convolution window in raster order. It then supplies the four windows of each pooling tile in top-left, top-right, bottom-left, bottom-right order. The core uses one filter and one input channel. The host supplies window boundaries by counting accepted pairs and padding by supplying zero pixels as needed.

![Streaming CNN datapath](architecture.png)

### Convolution, activation and pooling

Each pixel is zero-extended and interpreted as a positive signed number before the multiply. A 4-bit weight uses two's complement, with an allowed range of −8 to +7. The single multiplier produces a signed 7-bit product from −56 to +49. The single 16-bit signed accumulator adds nine of these products. The resulting window sum is in the range −504 to +441.

The ninth addition feeds ReLU, which returns zero for negative sums and otherwise passes the sum through as a 9-bit unsigned value. For each non-overlapping pooling group the circuit keeps the largest of four consecutive ReLU values. The pool returns this value and clears its running maximum for the next group.

A product register separates multiplication from the 16-bit add. The pool consumes a registered activation so its comparator sits on a separate timing path. The multiplier inputs resolve to zero during idle cycles and state updates are qualified by valid or completion signals. Sharing the MAC and keeping only a running maximum limit arithmetic and storage area.

### Clock and streaming protocol

1. With the project selected, drive `rst_n` low across a rising clock edge, then release it. Synchronous reset clears all partial work, both retained results and both flags.
2. Present the pixel and signed weight with `INPUT_VALID` high before a rising edge. With `ena` high, each such edge accepts one pair. Holding `INPUT_VALID` high streams one pair per edge. Driving it low inserts a gap. Deasserting `ena` blocks new samples while previously accepted samples drain.
3. After the ninth accepted pair, the activated convolution result is written and `CONV_DONE` goes high on the **next rising edge**. The flag stays high for one cycle. That same edge can also accept the first pair of the next window.
4. On the rising edge after the fourth `CONV_DONE`, the pooling result is written and `POOL_DONE` goes high for one cycle.
5. Read the latest activated convolution result with `POOL_SELECT = 0`, or the latest completed pool with `POOL_SELECT = 1`. The two result registers hold their values until updated. The selector changes only the output mux. The two flags are available in either mode.

With no stalls and the first pair accepted at edge 1, convolution flags rise at edges 10, 19, 28 and 37. The first pooling flag rises at edge 38. Further groups can continue without gaps.

### Pin assignments

| Chip pin | Function |
| --- | --- |
| `ui_in[2:0]` | Unsigned pixel, bit 0 is the LSB |
| `ui_in[6:3]` | Two's-complement weight, bit 6 is the sign bit |
| `ui_in[7]` | Input valid, active high |
| `uo_out[7:0]` | Selected result bits 7 through 0 |
| `uio_out[0]` | Selected result bit 8 |
| `uio_out[1]` | Convolution completion pulse |
| `uio_out[2]` | Pooling completion pulse |
| `uio_in[3]` | Output selection, 0 = activated convolution, 1 = pool |
| `uio[7:4]` | Unused, output drivers disabled |
| `clk`, `rst_n` | Rising-edge clock and synchronous active-low reset |

The ASIC drives UIO0 through UIO2 with `uio_oe = 8'b0000_0111`. On the Bidir PMOD, UIO0–UIO3 are pins 1–4. Connect the host as an input on UIO0–UIO2 and as an output on UIO3. [Official Tiny Tapeout demo-board PMOD pinout](https://github.com/TinyTapeout/tt-demo-pcb)

### Hardware utilization

The design fits one GF180 tile. Synthesis maps the RTL to 390 standard cells. The routed design uses 13,366.6 µm² of standard cells before fills, about 25.7% of the core area. Post-route timing meets the 20 MHz constraint at all analyzed corners. [Implementation and report details](https://github.com/SongCY96/ttgf26g-basic-cnn/blob/main/docs/implementation.md)

## How to test

Select the fabricated project on a Tiny Tapeout demo board. Connect the host or a logic analyzer to the dedicated outputs and bidirectional pins, using the board's ground as reference. Use the board clock or a clock generator to single-step the tests. The 20 MHz design constraint is an upper operating target for the flow. A lower clock rate works for manual setup. [Official demo-board guide](https://tinytapeout.com/guides/get-started-demoboard/)

- Reset the core and set UIO3 low. Hold the DIP input word at `0xBF` for nine rising edges. This gives valid = 1, pixel = 7, weight = +7. Drive valid low and provide another rising edge. With `CONV_DONE` high, read UIO0 = 1 and OUT7–OUT0 = `0xB9`, which give **441**.
- Send a window of `0xC7` (pixel 7, weight −8) to see ReLU return **0** for a raw sum of −504. With valid low, change the pixel and weight switches. The counters advance only for valid inputs accepted before the gap.
- Starting from reset, send these four windows, each repeating its listed pair nine times: (5, +1), (7, −8), (2, +1), (7, +1). Read the convolution results **45, 0, 18, 63**. Drive UIO3 high and read **63** after the pooling flag.

The Python reference and Cocotb tests check all 128 possible pixel-weight codes. The main stream covers 1,620 accepted pairs, 180 windows and 45 pools. A second test exercises reset, enable, valid gaps and pipeline draining. The same checks run on the routed netlist in the Tiny Tapeout workflow.

## External hardware

Use a Tiny Tapeout demo board and a clock source. The dedicated outputs carry binary result bits, so use a logic analyzer or the demo-board controller to read them.
