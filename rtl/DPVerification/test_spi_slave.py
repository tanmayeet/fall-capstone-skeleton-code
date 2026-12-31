import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer
from cocotb.utils import get_sim_time


async def reset_dut(dut):
    dut.rst_n.value = 0
    dut.cs_n.value = 1
    dut.sclk.value = 0
    dut.mosi.value = 0
    dut.tx_byte.value = 0
    for _ in range(4):
        await RisingEdge(dut.clk)
    await Timer(1, units="ns")
    dut.rst_n.value = 1
    for _ in range(4):
        await RisingEdge(dut.clk)


async def wait_clk_cycles(dut, n):
    for _ in range(n):
        await RisingEdge(dut.clk)
    await Timer(1, units="ns")


async def capture_rx_bytes(dut, out_list, stop_flag):
    prev_valid = 0
    while not stop_flag["done"]:
        await RisingEdge(dut.clk)
        await Timer(1, units="ns")
        curr_valid = int(dut.rx_valid.value)
        if curr_valid == 1 and prev_valid == 0:
            out_list.append(int(dut.rx_byte.value))
        prev_valid = curr_valid


async def spi_transfer_byte(dut, mosi_byte, sclk_half_ns=50, keep_cs_low=False):
    dut.sclk.value = 0
    dut.cs_n.value = 0
    # wait 4 spi_synchronizer time to detect cs_n falling 
    await Timer(sclk_half_ns, units="ns")

    miso_byte = 0
    for bit_idx in range(7, -1, -1):
        dut.mosi.value = (mosi_byte >> bit_idx) & 1
        await Timer(sclk_half_ns, units="ns")

        # Rising edge: MISO 
        dut.sclk.value = 1
        await Timer(1, units="ns")
        miso_bit = int(dut.miso.value)
        miso_byte = (miso_byte << 1) | miso_bit

        await Timer(sclk_half_ns - 1, units="ns")
        dut.sclk.value = 0

    # wait so sync finishes catching the 8th sclk edge
    await Timer(sclk_half_ns, units="ns")

    if not keep_cs_low:
        dut.cs_n.value = 1
        await Timer(sclk_half_ns, units="ns")

    return miso_byte


@cocotb.test()
async def test_spi_reset_and_miso_enable(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset_dut(dut)

    assert dut.rx_valid.value == 0, f"rx_valid high after reset: {dut.rx_valid.value}"
    assert dut.miso_enable.value == 0, "miso_enable should be 0 when cs_n=1"

    dut.cs_n.value = 0
    await wait_clk_cycles(dut, 5)
    assert dut.miso_enable.value == 1, "miso_enable should be 1 after cs_n falls"

    dut.cs_n.value = 1
    await wait_clk_cycles(dut, 5)
    assert dut.miso_enable.value == 0, "miso_enable should be 0 after cs_n rises"


@cocotb.test()
async def test_spi_full_duplex_and_unaligned_clk(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset_dut(dut)

    captured = []
    stop = {"done": False}
    cocotb.start_soon(capture_rx_bytes(dut, captured, stop))

    # asymmetry + edge cases (MSB/LSB, all 0s, all 1s)
    pairs = [
        (0xA5, 0x3C),
        (0x81, 0x42),
        (0x00, 0xFF),
        (0xFF, 0x00),
        (0x80, 0x01),
    ]

    # 53 ns half-period unaligned w 10 ns
    for mosi_val, tx_val in pairs:
        dut.tx_byte.value = tx_val
        miso_got = await spi_transfer_byte(dut, mosi_val, sclk_half_ns=53)
        assert miso_got == tx_val, (
            f"MISO mismatch at {get_sim_time('ns')} ns: "
            f"expected {tx_val:#04x}, got {miso_got:#04x}"
        )

    await wait_clk_cycles(dut, 6)
    stop["done"] = True

    expected_rx = [p[0] for p in pairs]
    assert captured == expected_rx, (
        f"RX bytes mismatch: expected {[hex(x) for x in expected_rx]}, "
        f"got {[hex(x) for x in captured]}"
    )


@cocotb.test()
async def test_spi_deselected_ignored(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset_dut(dut)

    captured = []
    stop = {"done": False}
    cocotb.start_soon(capture_rx_bytes(dut, captured, stop))

    # toggle sclk and mosi with cs_n held high
    dut.cs_n.value = 1
    dut.mosi.value = 1
    for _ in range(10):
        dut.sclk.value = 1
        await Timer(50, units="ns")
        dut.sclk.value = 0
        await Timer(50, units="ns")

    await wait_clk_cycles(dut, 5)
    stop["done"] = True

    assert dut.miso_enable.value == 0, "miso_enable asserted while cs_n=1"
    assert captured == [], f"Unexpected rx_valid while deselected: {captured}"


@cocotb.test()
async def test_spi_aborted_transfer_resyncs(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset_dut(dut)

    captured = []
    stop = {"done": False}
    cocotb.start_soon(capture_rx_bytes(dut, captured, stop))

    #send only 4 clock pulses, then abort by raising cs_n
    dut.cs_n.value = 0
    await Timer(50, units="ns")
    for _ in range(4):
        dut.mosi.value = 1
        await Timer(50, units="ns")
        dut.sclk.value = 1
        await Timer(50, units="ns")
        dut.sclk.value = 0
    await Timer(50, units="ns")
    dut.cs_n.value = 1
    await wait_clk_cycles(dut, 6)

    assert captured == [], f"Partial 4-bit transfer triggered rx_valid: {captured}"

    #full 8-bit transfer should align cleanly
    dut.tx_byte.value = 0x5A
    miso_got = await spi_transfer_byte(dut, 0xC3, sclk_half_ns=50)
    await wait_clk_cycles(dut, 6)
    stop["done"] = True

    assert miso_got == 0x5A, f"Post-abort MISO mismatch: expected 0x5a, got {miso_got:#04x}"
    assert captured == [0xC3], f"Post-abort RX mismatch: expected 0xc3, got {[hex(x) for x in captured]}"