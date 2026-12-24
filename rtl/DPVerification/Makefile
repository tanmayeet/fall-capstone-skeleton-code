TEST ?= alu

SIM ?= verilator
TOPLEVEL_LANG ?= verilog

# Path to the folder holding all .sv files
CPU_DIR := $(abspath $(CURDIR)/../cpu)

ifeq ($(TEST),datapath)
    VERILOG_SOURCES += $(wildcard $(CPU_DIR)/*.sv)
else
    VERILOG_SOURCES += $(CPU_DIR)/$(TEST).sv
endif

TOPLEVEL = $(TEST)
MODULE = test_$(TEST)

WAVES ?= 1

SIM_BUILD = sim_build/$(TEST)

include $(shell cocotb-config --makefiles)/Makefile.sim