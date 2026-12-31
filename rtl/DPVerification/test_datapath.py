import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

# Opcode map
OP_LOAD   = 0b000
OP_STORE  = 0b001
OP_OR     = 0b010
OP_AND    = 0b011
OP_XOR    = 0b100
OP_ADD    = 0b101
OP_SUB    = 0b110
OP_BRANCH = 0b111


def encode_mem(op, rd, addr_or_offset):
    """[7:5] op, [4:3] rd, [2:0] dmem addr (0..7) or signed branch offset (-4..3)."""
    return ((op & 0x7) << 5) | ((rd & 0x3) << 3) | (addr_or_offset & 0x7)


def encode_r_type(op, rd, rs):
    """[7:5] op, [4:3] rd (rs1 & dst_reg), [1:0] rs (rs2)."""
    return ((op & 0x7) << 5) | ((rd & 0x3) << 3) | (rs & 0x3)


async def load_imem_and_reset(dut, instructions):
    """ CPU reset (rst_n=0) while loading instructions into imem, then release."""
    dut.rst_n.value = 0
    dut.imem_write_enable.value = 1
    for addr, insn in enumerate(instructions):
        dut.imem_write_addr.value = addr
        dut.imem_write_data.value = insn
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")

    dut.imem_write_enable.value = 0
    dut.rst_n.value = 1
    await Timer(1, unit="ns")


@cocotb.test()
async def LOAD(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    # load dmem[0] into r1
    await load_imem_and_reset(dut, [encode_mem(OP_LOAD, rd=1, addr_or_offset=0)])

    dut.datamemory.dmem_reg[0].value = 42
    dut.datamemory.dmem_reg[1].value = 99
    await Timer(1, unit="ns")

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.registerfile.reg_file[1].value == 42, (
        f"Expected 42 in r1, got {dut.registerfile.reg_file[1].value}"
    )


@cocotb.test()
async def STORE(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    # Store r1 into dmem[1]
    await load_imem_and_reset(dut, [encode_mem(OP_STORE, rd=1, addr_or_offset=1)])

    dut.registerfile.reg_file[1].value = 42
    await Timer(1, unit="ns")

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    assert dut.datamemory.dmem_reg[1].value == 42, (
        f"Expected 42 in dmem[1], got {dut.datamemory.dmem_reg[1].value}"
    )


@cocotb.test()
async def AND(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await load_imem_and_reset(dut, [encode_r_type(OP_AND, rd=0, rs=1)])

    # -54 (0xCA) & -84 (0xAC) = -120 (0x88 / 136 unsigned)
    dut.registerfile.reg_file[0].value = (-54) & 0xFF
    dut.registerfile.reg_file[1].value = (-84) & 0xFF
    await Timer(1, unit="ns")

    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")

    expected = (-120) & 0