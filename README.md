# Basic CNN accelerator

This Wokwi model uses logic gates and flip-flops generated from the verified GF180 Verilog. The green LEDs show the nine result bits, with bit 8 at the left. The blue and yellow LEDs indicate convolution and pooling completion.

1. Start simulation. The clock selector starts in manual Step mode. With **Reset** at the left, press **Step** once. Then switch **Reset** to the right to run.
2. DIP switches **1–3** set the pixel. Switches **4–7** set the two's-complement weight, least significant bit first. Switch **8** is input valid. Keep **Enable** to the right to accept data.
3. Press **Step** once per pair. The convolution result updates one clock after every nine accepted pairs. The pool updates one clock after the fourth convolution completion.
4. The **Read source** switch selects convolution (left) or pooling (right).

For a quick check, set DIP 1–6 and 8 high, with DIP 7 low. This sends pixel 7 and weight +7. Step nine times, turn DIP 8 off, and step once more. The bit LEDs show **110111001**, or **441**, and CONV_DONE lights.

Browser verification exercised these pixel and weight pairs, each repeated for nine steps: (7, +7), (7, −8), (2, +1), and (7, +1). The convolution results were **441, 0, 18, 63**. The pooling output selected after the fourth window was **441**.

The Wokwi switches and LEDs represent the GF180 design's bidirectional signals for simulation. Use the [Verilog repository](https://github.com/SongCY96/ttgf26g-basic-cnn) for the verified on-chip pin assignments and physical build.
