import cocotb
from cocotb.clock import Clock,Timer
from cocotb.triggers import RisingEdge, ReadOnly
from cocotb.types import LogicArray, Range

async def reset(dut):
    dut.rst_n.value=0
    dut.mem_write.value=0
    dut.st_address.value=0
    dut.st_data.value=0
    dut.ld_addr.value=0
    await RisingEdge(dut.clk)
    dut.rst.n.value=1
    await RisingEdge(dut.clk)

@cocotb.test()
async def test_rf_reset(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)

    dut.wr_enable.value = 1
    for addr in range(4):
        dut.dst_reg.value = addr
        dut.wr_data.value = 0x10 + addr
        await RisingEdge(dut.clk)
    dut.wr_enable.value = 0

    dut.rst_n.value = 0
    await RisingEdge(dut.clk)
    dut.rst_n.value = 1

    for addr in range(4):
        dut.rs1.value = addr
        dut.rs2.value = addr
        await Timer(1, units="ns")
        assert dut.rs1_val.value == 0, f"r{addr} rs1 not 0 after reset: got {dut.rs1_val.value}"
        assert dut.rs2_val.value == 0, f"r{addr} rs2 not 0 after reset: got {dut.rs2_val.value}"

@cocotb.test()
async def test_rf_write_read_both_ports(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)

    test_data = [0xA5, 0x5A, 0xFF, 0x01]

    dut.wr_enable.value = 1
    for addr, val in enumerate(test_data):
        dut.dst_reg.value = addr
        dut.wr_data.value = val
        await RisingEdge(dut.clk)
    dut.wr_enable.value = 0

    for r1, r2 in [(0, 3), (1, 2), (2, 1), (3, 0), (2, 2)]:
        dut.rs1.value = r1
        dut.rs2.value = r2
        await Timer(1, units="ns")
        assert dut.rs1_val.value == test_data[r1], (
            f"rs1=r{r1}: expected {test_data[r1]:#x}, got {dut.rs1_val.value}"
        )
        assert dut.rs2_val.value == test_data[r2], (
            f"rs2=r{r2}: expected {test_data[r2]:#x}, got {dut.rs2_val.value}"
        )

@cocotb.test()
async def test_rf_write_disabled(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)

    dut.wr_enable.value = 1
    dut.dst_reg.value = 1
    dut.wr_data.value = 0xAA
    await RisingEdge(dut.clk)

    dut.wr_enable.value = 0
    dut.dst_reg.value = 1
    dut.wr_data.value = 0x55
    dut.rs1.value = 1
    dut.rs2.value = 1
    await RisingEdge(dut.clk)
    await ReadOnly()

    assert dut.rs1_val.value == 0xAA, f"rs1 overwrote when wr_enable=0: got {dut.rs1_val.value}"
    assert dut.rs2_val.value == 0xAA, f"rs2 overwrote when wr_enable=0: got {dut.rs2_val.value}"

@cocotb.test()
async def test_rf_read_during_write(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)

    dut.wr_enable.value = 1
    dut.dst_reg.value = 2
    dut.wr_data.value = 0x12
    await RisingEdge(dut.clk)

    dut.rs1.value = 2
    dut.rs2.value = 2
    dut.dst_reg.value = 2
    dut.wr_data.value = 0x99
    dut.wr_enable.value = 1

    await Timer(1, units="ns")
    assert dut.rs1_val.value == 0x12, f"Before clk: rs1 expected 0x12, got {dut.rs1_val.value}"
    assert dut.rs2_val.value == 0x12, f"Before clk: rs2 expected 0x12, got {dut.rs2_val.value}"

    await RisingEdge(dut.clk)
    await ReadOnly()
    assert dut.rs1_val.value == 0x99, f"After clk: rs1 expected 0x99, got {dut.rs1_val.value}"
    assert dut.rs2_val.value == 0x99, f"After clk: rs2 expected 0x99, got {dut.rs2_val.value}"