import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, ReadOnly, Timer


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
async def dmem_reset(dut):
    cocotb.start_soon(Clock(dut.clk,10,units="ns").start())
    await reset(dut)

    for addr in range(4):
        dut.ld_addr.value=addr
        await Timer(1, units="ns")
        assert dut.ld_data.value==0, f"Addr {addr} not 0 after reset: got {int(dut.ld_data.value)}"
@cocotb.test()
async def dmem_write_read_all(dut):
    cocotb.start_soon(Clock(dut.clk,10,units="ns").start())
    await reset(dut)
    test_data=[0x11,0x22,0x33,0x44]

    dut.mem_write.value=1
    for addr,val in enumerate(test_data):
        dut.st_address.value=addr
        dut.st_data.value=val
        await RisingEdge(dut.clk)
    dut.mem_write.value=0

    for addr,expected in enumerate(test_data):
        dut.ld_addr.value=addr
        await Timer(1, units="ns")
        assert dut.ld_data.value == expected,f"Addr {addr}: expected {expected:#x}, got {int(dut.ld_data.value):#x}"

@cocotb.test()
async def dmem_write_disabled(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)

    # Store 0xAA at addr 2
    dut.mem_write.value = 1
    dut.st_address.value = 2
    dut.st_data.value = 0xAA
    await RisingEdge(dut.clk)

    # Attempt write with mem_write = 0
    dut.mem_write.value = 0
    dut.st_address.value = 2
    dut.st_data.value = 0xFF
    await RisingEdge(dut.clk)
    await ReadOnly()

    dut.ld_addr.value = 2
    await Timer(1, units="ns")
    assert dut.ld_data.value == 0xAA, f"Memory overwrote when mem_write=0: got {int(dut.ld_data.value):#x}"