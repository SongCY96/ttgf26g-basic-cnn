# Basic CNN Hardware Accelerator for TTGF26g

This GF180 design streams a 3 × 3 convolution through one signed multiply-accumulate datapath, applies ReLU and performs a 2 × 2 max pool. A valid pixel and weight pair can be accepted on every rising clock edge. The core uses one Tiny Tapeout tile and retains the most recent convolution and pooling results for selection on the pins.

[Architecture, pin assignments and demo-board instructions](docs/info.md) · [Implementation metrics and reports](docs/implementation.md)

## Verify locally

~~~sh
python -m pip install -r test/requirements.txt
make -C test
python -m cocotb_tools.check_results test/results.xml
~~~

Use Icarus Verilog. The tests compare the output data, result selection and completion flags against the Python integer reference model. [Testbench and waveform details](test/README.md)

## Build

The project uses the official GF180 Verilog template and the `ttgf26g` action tag with the `gf180mcuD` PDK. The flow targets a 50 ns clock period. Pushing to GitHub runs RTL tests, datasheet generation, synthesis, placement, routing, timing, physical precheck and gate-level tests. The GDS workflow archives the build and deploys the layout viewer.

[Official GF180 template](https://github.com/TinyTapeout/ttgf-verilog-template) · [TTGF26g workflow](https://github.com/TinyTapeout/tt-gds-action/tree/ttgf26g) · [Actions](https://github.com/SongCY96/ttgf26g-basic-cnn/actions)
