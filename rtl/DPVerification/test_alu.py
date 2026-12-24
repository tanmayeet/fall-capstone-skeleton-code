import cocotb
from cocotb.clock import Clock,Timer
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
    dut.op.value=0b000
    dut.src_1.value=50 #store into register 1
    dut.src_2.value=100 #load from memory address:

    await Timer(1, units="ns")

    assert dut.dst_val.value==50
    assert dut.zero.value == 0, f"Expected zero=0, got {int(dut.zero.value)}"
@cocotb.test
async def STORE(dut):
    dut.op.value=0b001
    dut.src_1.value=50
    dut.src_2.value=100

    await Timer(1, units="ns")
    
    assert dut.dst_val.value==50
    assert dut.zero.value == 0, f"Expected zero=0, got {int(dut.zero.value)}"
@cocotb.test
async def AND(dut):
    dut.op.value=0b011
    dut.src_1.value=0b00111111
    dut.src_2.value=0b11001111

    await Timer(1, units="ns")
    
    assert dut.dst_val.value==0b00001111
    assert dut.zero.value == 0, f"Expected zero=0, got {int(dut.zero.value)}"
@cocotb.test
async def OR(dut):
    dut.op.value=0b010
    dut.src_1.value=0b00110011
    dut.src_2.value=0b11001100

    await Timer(1, units="ns")
    
    assert dut.dst_val.value==0b11111111
    assert dut.zero.value == 0, f"Expected zero=0, got {int(dut.zero.value)}"
@cocotb.test
async def XOR(dut):
    dut.op.value=0b100
    dut.src_1.value=0b00111111
    dut.src_2.value=0b11001111

    await Timer(1, units="ns")
    
    assert dut.dst_val.value==0b11110000
    assert dut.zero.value == 0, f"Expected zero=0, got {int(dut.zero.value)}"
@cocotb.test
async def ADD(dut):
    dut.op.value=0b101
    dut.src_1.value=50
    dut.src_2.value=100

    await Timer(1, units="ns")
    
    assert dut.dst_val.value==150
    assert dut.zero.value == 0, f"Expected zero=0, got {int(dut.zero.value)}"
@cocotb.test
async def SUBTRACT(dut):
    dut.op.value=0b000
    dut.src_1.value=100
    dut.src_2.value=50

    await Timer(1, units="ns")
    
    assert dut.dst_val.value==50
    assert dut.zero.value == 0, f"Expected zero=0, got {int(dut.zero.value)}"

@cocotb.test()
async def test_alu_branch_taken(dut):
    dut.op.value = 0b111   # BRANCH (assuming ALU subtracts src_1 - src_2)
    dut.src_1.value = 42
    dut.src_2.value = 42

    await Timer(1, units="ns")

    assert dut.zero.value == 1, f"Expected zero=1 (branch taken), got {int(dut.zero.value)}"

@cocotb.test()
async def test_alu_branch_not_taken(dut):
    dut.op.value = 0b111   # BRANCH
    dut.src_1.value = 42
    dut.src_2.value = 10

    await Timer(1, units="ns")

    assert dut.zero.value == 0, f"Expected zero=0 (branch not taken), got {int(dut.zero.value)}"
