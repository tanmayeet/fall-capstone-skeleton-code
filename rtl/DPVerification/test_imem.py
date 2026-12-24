import cocotb
from cocotb.clock import Clock, Timer
from cocotb.triggers import RisingEdge
from cocotb.types import LogicArray, Range


@cocotb.test()
async def imem_all_addresses(dut):
    await Timer(1, units="ns")

    test_prog = [0b00000000, 0b11111111, 0b10100101, 0b01011010]

    for i, insn in enumerate(test_prog):
        dut.imem_reg[i].value = insn

    # 1. Sequential read check across every address
    for addr, expected in enumerate(test_prog):
        dut.pc.value = addr
        await Timer(1, units="ns")
        assert (
            dut.instruction.value == expected
        ), f"PC={addr}: expected {expected:08b}, got {dut.instruction.value}"

    # 2. Non-sequential jumps (simulates branching)
    for addr in [3, 1, 2, 0, 3]:
        dut.pc.value = addr
        await Timer(1, units="ns")
        expected = test_prog[addr]
        assert (
            dut.instruction.value == expected
        ), f"Jump PC={addr}: expected {expected:08b}, got {dut.instruction.value}"


@cocotb.test()
async def imem_initial_program(dut):
    expected_prog = [0b00000000, 0b10100001, 0b00100010, 0b11100000]

    for addr, expected in enumerate(expected_prog):
        dut.pc.value = addr
        await Timer(1, units="ns")
        assert (
            dut.instruction.value == expected
        ), f"Initial PC={addr}: expected {expected:08b}, got {dut.instruction.value}"