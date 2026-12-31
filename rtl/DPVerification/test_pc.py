import cocotb
from cocotb.clock import Clock
from cocotb.triggers import RisingEdge, Timer

async def reset(dut):
    dut.rst_n.value = 0
    dut.branch_taken.value = 0
    dut.branch_pc.value = 0
    await RisingEdge(dut.clk)
    await Timer(1, units="ns")
    dut.rst_n.value = 1

@cocotb.test()
async def test_pc_increment_and_wrap(dut):
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    await reset(dut)

    assert dut.pc_out.value == 0, f"Expected PC=0 after reset, got {dut.pc_out.value}"

    # verify seq count and wraparound for IMEM_SIZE=8 (3-bit PC)
    dut.branch_taken.value = 0
    for expected in [1, 2, 3, 4, 5, 6, 7, 0, 1]:
        await RisingEdge(dut.clk)
        await Timer(1, unit="ns")
        assert dut.pc_out.value == expected, (
            f"Expected PC={expected}, got {dut.pc_out.value}"
        )

@cocotb.test()
async def test_pc_branch_taken_and_resume(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)

    # forward (0->3), backward (3->1), and self-loop (1->1)
    for target in [3, 1, 1]:
        dut.branch_taken.value = 1
        dut.branch_pc.value = target
        await RisingEdge(dut.clk)
        await Timer(1, units="ns")
        assert dut.pc_out.value == target, (
            f"Branch to {target}: expected PC={target}, got {dut.pc_out.value}"
        )

    # clear branch_taken and verify PC resumes incrementing (1->2)
    dut.branch_taken.value = 0
    dut.branch_pc.value = 0  # decoy target that must be ignored
    await RisingEdge(dut.clk)
    await Timer(1, units="ns")
    assert dut.pc_out.value == 2, (
        f"After branch cleared: expected PC=2, got {dut.pc_out.value}"
    )

@cocotb.test()
async def test_pc_branch_not_taken_ignores_target(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)

    dut.branch_taken.value = 0
    for decoy_target, expected in [(3, 1), (0, 2), (1, 3)]:
        dut.branch_pc.value = decoy_target
        await RisingEdge(dut.clk)
        await Timer(1, units="ns")
        assert dut.pc_out.value == expected, (
            f"branch_taken=0 (branch_pc={decoy_target}): expected PC={expected}, got {dut.pc_out.value}"
        )

@cocotb.test()
async def test_pc_reset_mid_run_and_priority(dut):
    cocotb.start_soon(Clock(dut.clk, 10, units="ns").start())
    await reset(dut)

    # move PC away from 0 first
    dut.branch_taken.value = 1
    dut.branch_pc.value = 2
    await RisingEdge(dut.clk)
    await Timer(1, units="ns")
    assert dut.pc_out.value == 2, f"Setup failed: expected PC=2, got {dut.pc_out.value}"

    # reset and branch simultaneously; reset must win
    dut.rst_n.value = 0
    dut.branch_taken.value = 1
    dut.branch_pc.value = 3
    await RisingEdge(dut.clk)
    await Timer(1, units="ns")
    assert dut.pc_out.value == 0, (
        f"Reset should override branch: expected PC=0, got {dut.pc_out.value}"
    )

    # release reset and confirm normal counting resumes
    dut.rst_n.value = 1
    dut.branch_taken.value = 0
    await RisingEdge(dut.clk)
    await Timer(1, units="ns")
    assert dut.pc_out.value == 1, (
        f"Expected PC=1 after releasing reset, got {dut.pc_out.value}"
    )