import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer


async def reset(dut):
    dut.write_enable.value = 0
    dut.write_addr.value = 0
    dut.write_data.value = 0
    dut.pc.value = 0
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")


@cocotb.test()
async def test_imem_write_and_read_all(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await reset(dut)

    test_prog = [0x00, 0xFF, 0xA5, 0x5A, 0x81, 0x42, 0xC3, 0x3C]

    # load all 8 instruction slots via write port
    dut.write_enable.value = 1
    for addr, insn in enumerate(test_prog):
        dut.write_addr.value = addr
        dut.write_data.value = insn
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

    dut.write_enable.value = 0

    #sequential read check across addresses 0..7
    for addr, expected in enumerate(test_prog):
        dut.pc.value = addr
        await Timer(1, unit="ns")
        assert dut.instruction.value == expected, (
            f"PC={addr}: expected {expected:#04x}, got {dut.instruction.value}"
        )

    #nnon-sequential jumps (simulates branching)
    for addr in [7, 2, 5, 0, 6, 1, 4, 3]:
        dut.pc.value = addr
        await Timer(1, unit="ns")
        expected = test_prog[addr]
        assert dut.instruction.value == expected, (
            f"Jump PC={addr}: expected {expected:#04x}, got {dut.instruction.value}"
        )


@cocotb.test()
async def test_imem_write_disabled(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await reset(dut)

    #  0xB4 @ address 3
    dut.write_enable.value = 1
    dut.write_addr.value = 3
    dut.write_data.value = 0xB4
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    # try overwrite with write_enable = 0
    dut.write_enable.value = 0
    dut.write_addr.value = 3
    dut.write_data.value = 0xFF
    dut.pc.value = 3
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.instruction.value == 0xB4, (
        f"imem overwrote when write_enable=0: got {dut.instruction.value}"
    )


@cocotb.test()
async def test_imem_overwrite(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await reset(dut)

    # write initial instruction, then overwrite it
    dut.write_enable.value = 1
    dut.write_addr.value = 6
    dut.write_data.value = 0x12
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    dut.write_data.value = 0x9E
    dut.pc.value = 6
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.instruction.value == 0x9E, (
        f"Overwrite failed at PC=6: expected 0x9e, got {dut.instruction.value}"
    )