// you can remove if you don't plan to support ld/st
module dmem #(
    parameter DMEM_SIZE = 8 // changed from 4 to 8 (3 bits for src allows for 8 dmem addresses)
)(
    input logic clk,
    input logic rst_n, // not using it to reset DMEM (unnecessary), but to prevent stores when resetting

    input logic [7:0] st_data, // 8-bit data to be stored
    input logic [$clog2(DMEM_SIZE)-1:0] st_address, // 3-bit address where data is stored to
    input logic mem_write, // active high

    input logic [$clog2(DMEM_SIZE)-1:0] ld_addr, // 3-bit address to load data from
    output logic [7:0] ld_data // 8-bit data to be loaded
);

    // 8-deep data memory of 8-bit data (changed from 4-deep to 8-deep)
    logic [7:0] dmem_reg [0:DMEM_SIZE-1];

    assign ld_data = dmem_reg[ld_addr]; // load only reads memory so can be asynchronous

    always_ff @(posedge clk) begin
        if (mem_write && rst_n) begin // store writes to memory so synchronous, and only when mem_write high and reset high (not active)
            dmem_reg[st_address] <= st_data;
        end
    end

endmodule