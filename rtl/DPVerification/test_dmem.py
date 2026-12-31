import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


async def reset(dut):
    dut.rst_n.value = 1
    dut.mem_write.value = 0
    dut.st_address.value = 0
    dut.st_data.value = 0
    dut.ld_addr.value = 0
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")


@cocotb.test()
async def test_dmem_write_read_all(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await reset(dut)

    test_data = [0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88]

    # write all 8 addresses
    dut.mem_write.value = 1
    for addr, val in enumerate(test_data):
        dut.st_address.value = addr
        dut.st_data.value = val
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

    dut.mem_write.value = 0

    # read all 8 addresses
    for addr, expected in enumerate(test_data):
        dut.ld_addr.value = addr
        await Timer(1, unit="ns")
        assert dut.ld_data.value == expected, (
            f"Addr {addr}: expected {expected:#04x}, got {dut.ld_data.value}"
        )


@cocotb.test()
async def test_dmem_write_disabled(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await reset(dut)

    # 0xAA @ addr 2
    dut.mem_write.value = 1
    dut.st_address.value = 2
    dut.st_data.value = 0xAA
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    # overwrite w mem_write = 0
    dut.mem_write.value = 0
    dut.st_address.value = 2
    dut.st_data.value = 0xFF
    dut.ld_addr.value = 2
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.ld_data.value == 0xAA, (
        f"Memory overwrote when mem_write=0: got {dut.ld_data.value}"
    )


@cocotb.test()
async def test_dmem_reset_blocks_write(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await reset(dut)

    # 0x5A @ addr 5 while out of reset
    dut.mem_write.value = 1
    dut.st_address.value = 5
    dut.st_data.value = 0x5A
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    # active-low reset while keeping mem_write = 1
    dut.rst_n.value = 0
    dut.mem_write.value = 1
    dut.st_address.value = 5
    dut.st_data.value = 0xFF
    dut.ld_addr.value = 5
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.ld_data.value == 0x5A, (
        f"Store went through during rst_n=0: expected 0x5a, got {dut.ld_data.value}"
    )

    # Release reset and confirm normal overwrite works again
    dut.rst_n.value = 1
    dut.st_data.value = 0xC3
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.ld_data.value == 0xC3, (
        f"Store failed after releasing rst_n: expected 0xc3, got {dut.ld_data.value}"
    )