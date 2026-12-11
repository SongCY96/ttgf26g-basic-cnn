# Verification

Use Icarus Verilog and install the dependencies in `requirements.txt`.

~~~sh
python -m pip install -r test/requirements.txt
make -C test
python -m cocotb_tools.check_results test/results.xml
~~~

The integer reference model batches nine input pairs per convolution and groups four activations per maximum. The testbench checks both output selections and all output-enable and completion bits on every cycle, including idle cycles. The directed tests and fixed-seed stream cover all 128 pixel and weight codes, signed accumulation, ReLU at zero and below zero, each pooling winner position, reset, stalls, and continuous input. Results are in `test/results.xml` and the waveform is in `test/tb.fst`.

The Tiny Tapeout gate-level job runs the same tests against the powered, routed netlist.
