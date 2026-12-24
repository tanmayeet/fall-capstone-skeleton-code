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
# Format is: opcode: (reg_write, mem_write, mem_to_reg, branch, alu_op, alu_src)
EXPECTED = {
    0b000: (1, 0, 1, 0, 0b000, 1),     # LOAD
    0b001: (0, 1, None, 0, 0b001, 1),  # STORE
    0b010: (1, 0, 0, 0, 0b010, 0),     # OR
    0b011: (1, 0, 0, 0, 0b011, 0),     # AND
    0b100: (1, 0, 0, 0, 0b100, 0),     # XOR
    0b101: (1, 0, 0, 0, 0b101, 0),     # ADD
    0b110: (1, 0, 0, 0, 0b110, 0),     # SUB
    0b111: (0, 0, None, 1, 0b111, 0),  # BRANCH
}

@cocotb.test()
async def test_all_opcodes(dut):
    for opcode, (rw, mw, m2r, br, alu_op, alu_src) in EXPECTED.items():
        # Test with lower 5 bits as all 0s and all 1s
        for lower_bits in (0b00000, 0b11111):
            dut.insn.value = (opcode << 5) | lower_bits
            await Timer(1, units="ns")

            assert dut.reg_write.value == rw, f"op={opcode:03b}: reg_write expected {rw}, got {int(dut.reg_write.value)}"
            assert dut.mem_write.value == mw, f"op={opcode:03b}: mem_write expected {mw}, got {int(dut.mem_write.value)}"
            assert dut.branch.value == br, f"op={opcode:03b}: branch expected {br}, got {int(dut.branch.value)}"
            assert dut.alu_op.value == alu_op, f"op={opcode:03b}: alu_op expected {alu_op:03b}, got {int(dut.alu_op.value):03b}"
            assert dut.alu_src.value == alu_src, f"op={opcode:03b}: alu_src expected {alu_src}, got {int(dut.alu_src.value)}"

            if m2r is not None:
                assert dut.mem_to_reg.value == m2r, f"op={opcode:03b}: mem_to_reg expected {m2r}, got {int(dut.mem_to_reg.value)}"