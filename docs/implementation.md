# GF180 implementation

The 1 × 1 tile is hardened with LibreLane 3.0.14 and the GF180MCU D 7-track standard cells. The clock period is 50 ns (20 MHz). The table below uses a local run of the same design and Tiny Tapeout flow. The linked Actions run archives the hosted build reports.

| Metric | Result |
| --- | ---: |
| Macro dimensions | 346.64 × 160.72 µm |
| Macro area | 55,712 µm² |
| Yosys mapped cells | 390 |
| Yosys mapped cell area | 9,208.864 µm² |
| Placed standard cells before fill insertion | 857 |
| Placed standard-cell area before fill insertion | 13,366.6 µm² |
| Core utilization before fill insertion | 25.7% |
| Worst setup slack | +18.398 ns |
| Worst hold slack | +0.427 ns |
| Nominal vectorless power estimate at 3.30 V, 25 °C | 0.595 mW |
| Setup, hold, max-slew and max-capacitance violations | 0 |
| Detailed-route DRC, Magic DRC, Netgen LVS and route antenna violations | 0 |

The placed count includes taps, endcaps, ties and clock-tree cells. The lowest-slack path in the extracted slow corner runs from UIO3 (result selector) to UIO0 (result bit 8). The path contributes about 11.35 ns after subtracting the 10 ns external input arrival budget. The power figure uses static activity assumptions and excludes board power.

## Optimization

The product register splits the signed multiply from accumulation. Reset clears the product-valid flag, which removes the need for a reset mux on each product register bit. The pooling comparator works from a registered activation. Valid-qualified registers and idle operand isolation suppress state changes during bubbles. The design keeps one Yosys multiplier and one running pooling maximum.

The initial route had +9.961 ns of worst setup slack, 13,805.6 µm² of placed standard-cell area before fills, and a 0.674 mW nominal vectorless estimate. Avoiding delay cells for fanout repair, using global-route parasitics for buffer repair and sizing the clock tree brought all slew and capacitance checks within limits. At the same 50 ns constraint, the final run used 3.2% less placed cell area and had an 11.8% lower nominal vectorless power estimate.

## Build reports

The GitHub Actions GDS run publishes the Yosys synthesis report, LibreLane metrics, OpenROAD timing and power reports, physical verification logs, and the GDSII layout. The `GDS_logs` artifact keeps the full tool output. The `tt_submission` artifact includes the layout and netlist. [GitHub Actions](https://github.com/SongCY96/ttgf26g-basic-cnn/actions/workflows/gds.yaml)
