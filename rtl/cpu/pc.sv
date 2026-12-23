// increment pc every clock cycle, changing which instruction is executed; if you support branch, take that pc instead on branch_taken
module pc #(
    parameter IMEM_SIZE = 4
)(
    input logic clk,
    input logic rst_n,

    input logic branch_taken,
    input logic [$clog2(IMEM_SIZE)-1:0] branch_pc,

    output logic [$clog2(IMEM_SIZE)-1:0] pc_out
);

    always_ff @(posedge clk or negedge rst_n) begin // add or negedge rst_n for async reset, negedge because rst_n is usually high
        if (!rst_n) begin
            pc_out <= '0;               // reset: start at instruction 0, the ' makes every bit 0
        end else if (branch_taken) begin
            pc_out <= branch_pc;        // branch: jump to the target
        end else begin
            pc_out <= pc_out + 1;       // otherwise: next instruction
        end
    end

endmodule