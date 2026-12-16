import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge
from cocotb.types import LogicArray, Range
# 000: load
# 001: store
# 011: and
# 010:or
# 100:XOR
# 101:add
# 110:subtract
# 111:branch


@cocotb.test
async def LOAD(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    dut.data_mem.dmem[0].value = 42  # Put 42 at address 0
    dut.data_mem.dmem[1].value = 99  # Put 99 at address 1
    dut.op.value=0b000
    dut.rd.value=0b00 #store into register 1
    dut.src.value=0b001 #load from memory address: 

    # 4. Step the clock and verify the register received the value from data memory
    await RisingEdge(dut.clk)
    assert (
        dut.reg_file.regs[1].value == 42
    ), f"Expected 42 in r1, got {int(dut.reg_file.regs[1].value)}"
@cocotb.test
async def STORE(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    dut.reg_file.regs[1].value = 42
    dut.op.value=0b001
    dut.rd.value=0b00 #store into register 1
    dut.src.value=0b001#load from memory address: 

    # 4. Step the clock and verify the register received the value from data memory
    await RisingEdge(dut.clk)
    assert (
        dut.data_mem.dmem[1].value == 42  # Put 99 at address 1
    ), f"Expected 42 in r1, got {int(dut.reg_file.regs[1].value)}"
@cocotb.test
async def AND(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    dut.reg_file.regs[0].value = -54
    dut.reg_file.regs[1].value = -84
    dut.op.value=0b011
    dut.rd.value=0b00 #store into register 1
    dut.src.value=0b011#load from memory address: 
    
    await RisingEdge(dut.clk)
    assert (
        dut.reg_file.regs[0].value == -120  # Put 99 at address 1
    ), f"Expected 42 in r1, got {int(dut.reg_file.regs[1].value)}"
@cocotb.test
async def OR(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    dut.reg_file.regs[0].value = 0b10110011
    dut.reg_file.regs[1].value = 0b11001101
    dut.op.value=0b010
    dut.rd.value=0b00 #store into register 1
    dut.src.value=0b011#use register 01(the 1 at the end is extra)
    

    # 4. Step the clock and verify the register received the value from data memory
    await RisingEdge(dut.clk)
    assert (
        dut.reg_file.regs[0].value == (0b11111111)  # Put 99 at address 1
    ), f"Expected 42 in r1, got {int(dut.reg_file.regs[1].value)}"
@cocotb.test
async def XOR(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    dut.reg_file.regs[0].value = 0b11111111
    dut.reg_file.regs[1].value = 0b11001101
    dut.op.value=0b100
    dut.rd.value=0b00 #store into register 0
    dut.src.value=0b011#use register 1(the 1 at the end is extra)

    # 4. Step the clock and verify the register received the value from data memory
    await RisingEdge(dut.clk)
    assert (
        dut.reg_file.regs[0].value == 0b00110010
    ), f"Expected 100 in r0, got {int(dut.reg_file.regs[1].value)}"
@cocotb.test
async def ADD(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    dut.reg_file.regs[0].value = 71
    dut.reg_file.regs[1].value = 29
    dut.op.value=0b101
    dut.rd.value=0b00 #store into register 0
    dut.src.value=0b011 #use register 1(the 1 at the end is extra)
    

    # 4. Step the clock and verify the register received the value from data memory
    await RisingEdge(dut.clk)
    assert (
        dut.reg_file.regs[0].value == 100
    ), f"Expected 100 in r0, got {int(dut.reg_file.regs[1].value)}"
@cocotb.test
async def SUBTRACT(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    dut.reg_file.regs[0].value = 71
    dut.reg_file.regs[1].value = 29
    dut.op.value=0b110
    dut.rd.value=0b00 #store into register 0
    dut.src.value=0b011#use register 1(the 1 at the end is extra)

    # 4. Step the clock and verify the register received the value from data memory
    await RisingEdge(dut.clk)
    assert (
        dut.reg_file.regs[0].value == 42
    ), f"Expected 42 in r0, got {int(dut.reg_file.regs[0].value)}"

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly

@cocotb.test()
async def BRANCH_TAKEN(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    # 1. Reset first (PC starts at 0)
    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    # 2. Set condition so ALU zero flag = 1 (regs[0] == 0)
    dut.reg_file.regs[0].value = 0
    dut.op.value = 0b111   # BRANCH
    dut.rd.value = 0b00    # check r0
    dut.src.value = 0b101  # target address (5)

    # 3. Step clock and verify PC jumped
    await RisingEdge(dut.clk)
    await ReadOnly()

    assert (
        dut.pc.value == 5
    ), f"Expected PC=5 on taken branch, got {int(dut.pc.value)}"


@cocotb.test()
async def BRANCH_NOT_TAKEN(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())

    # 1. Reset first (PC starts at 0)
    dut.rst.value = 1
    await RisingEdge(dut.clk)
    dut.rst.value = 0

    # 2. Set condition so ALU zero flag = 0 (regs[0] != 0)
    dut.reg_file.regs[0].value = 42
    dut.op.value = 0b111   # BRANCH
    dut.rd.value = 0b00    # check r0
    dut.src.value = 0b101  # target address (should be ignored)

    # 3. Step clock and verify PC just incremented normally
    await RisingEdge(dut.clk)
    await ReadOnly()

    assert (
        dut.pc.value == 1
    ), f"Expected PC=1 on not-taken branch, got {int(dut.pc.value)}"