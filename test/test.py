import random

import cocotb
from cocotb.triggers import Timer

from reference_model import StreamReference, convolution, max_pool, relu


class Driver:
    def __init__(self, dut):
        self.dut = dut
        self.reference = StreamReference()
        self.convolutions = 0
        self.pools = 0
        self.samples = 0

    async def step(self, pixel=0, weight=0, valid=False, enabled=True, reset=False):
        dut = self.dut
        dut.clk.value = 0
        dut.ena.value = enabled
        dut.rst_n.value = not reset
        dut.ui_in.value = pixel | ((weight & 0xF) << 3) | (int(valid) << 7)
        # Change the read selector on both sides of the edge.
        pool_first = self.reference.edge & 1
        dut.uio_in.value = 0xA5 | (pool_first << 3)
        await Timer(25, unit="ns")
        dut.clk.value = 1
        conv, pool, conv_done, pool_done = self.reference.step(
            pixel, weight, valid, enabled, reset
        )

        for selects_pool, settle_ns in ((pool_first, 15), (1 - pool_first, 10)):
            dut.uio_in.value = 0xA5 | (selects_pool << 3)
            await Timer(settle_ns, unit="ns")
            expected = pool if selects_pool else conv
            context = f"edge {self.reference.edge}, pool select {selects_pool}"
            expected_uio = (expected >> 8) | (conv_done << 1) | (pool_done << 2)
            assert int(dut.uo_out.value) == (expected & 0xFF), context
            assert int(dut.uio_out.value) == expected_uio, context
            assert int(dut.uio_oe.value) == 0x07, context

        self.samples += int(valid and enabled and not reset)
        self.convolutions += int(conv_done)
        self.pools += int(pool_done)

    async def window(self, window, rng=None):
        for pixel, weight in window:
            if rng and rng.getrandbits(1):
                await self.step(rng.randrange(8), rng.randrange(-8, 8))
            await self.step(pixel, weight, valid=True)


@cocotb.test()
async def full_range_and_pooling(dut):
    driver = Driver(dut)
    await driver.step(reset=True)

    positive = [(7, 7)] * 9
    negative = [(7, -8)] * 9
    zero = [(7, 7), (7, -7)] + [(0, -8)] * 7
    mixed = [(7, -8), (7, 7), (6, 7), (4, -1), (5, 2),
             (3, -2), (1, 1), (2, 0), (0, -8)]
    assert [convolution(window) for window in (positive, negative, zero, mixed)] == [
        441, -504, 0, 36
    ]
    assert max_pool([relu(convolution(w)) for w in (positive, negative, zero, mixed)]) == 441
    for window in (positive, negative, zero, mixed):
        await driver.window(window)

    for winner in range(4):
        for position in range(4):
            await driver.window([(5, 5 if position == winner else position)] * 9)

    # Exercise each pixel/weight code in a window with enough positive bias
    # to observe its signed contribution at the ReLU output.
    for pixel in range(8):
        for weight in range(-8, 8):
            await driver.window([(pixel, weight), (7, 7), (7, 7)] + [(0, 0)] * 6)

    rng = random.Random(26)
    for _ in range(32):
        await driver.window(
            [(rng.randrange(8), rng.randrange(-8, 8)) for _ in range(9)], rng
        )
    await driver.step()
    await driver.step()

    assert (driver.samples, driver.convolutions, driver.pools) == (1620, 180, 45)
    dut._log.info("Verified 1,620 accepted pairs, 180 convolution windows and 45 pools")


@cocotb.test()
async def reset_enable_and_valid(dut):
    driver = Driver(dut)
    await driver.step(7, -8, valid=True, reset=True)
    # Reset on the edge that would otherwise have finished a convolution.
    await driver.window([(7, 7)] * 9)
    await driver.step(7, 7, valid=True, reset=True)
    await driver.step(valid=True, enabled=False)
    assert driver.convolutions == 0

    # Leave three complete windows and a partial fourth. Reset must clear both
    # counters and the in-flight product, as well as both published results.
    for _ in range(3):
        await driver.window([(7, 7)] * 9)
    for _ in range(5):
        await driver.step(7, -8, valid=True)
    await driver.step(7, -8, valid=True, reset=True)
    assert driver.convolutions == 3
    assert driver.pools == 0

    for _ in range(4):
        for _ in range(9):
            await driver.step(7, -8)  # valid low despite a changing/negative operand
            await driver.step(7, 7, valid=True, enabled=False)
            await driver.step(2, 3, valid=True)
    # Pending accepted samples drain when ena drops.
    await driver.step(enabled=False)
    await driver.step(enabled=False)
    assert driver.convolutions == 7
    assert driver.pools == 1
    await driver.step(reset=True)
