// register file -- you read two source registers at the start, then write back a dest reg
// you may have to tune the input sizes based on the number of registers you have
module rf #(
    parameter RF_SIZE = 4 // 4 registers
)(
    input logic clk,
    input logic rst_n,

    input logic [$clog2(RF_SIZE)-1:0] rs1, // 2-bit address of rs
    // input logic [$clog2(RF_SIZE)-1:0] rs2, (we read one source register)

    output logic [7:0] rs1_val, // rs's 8-bit value
    // output logic [7:0] rs2_val,

    input logic [$clog2(RF_SIZE)-1:0] dst_reg, // 2-bit address of rd
    input logic [7:0] wr_data, // 8-bit data to be written to dst_reg
    input logic wr_enable // only write when wr_enable is high
);

    logic [7:0] reg_file [0:RF_SIZE-1]; // 4 registers that each store 8 bits

    assign rs1_val = reg_file[rs1]; // read is asynchronous (combinational)

    always_ff @(posedge clk or negedge rst_n) begin // write is synchronous, new value is stored on the rising clock edge
        if (!rst_n) begin
            for (int i = 0; i < RF_SIZE; i++) begin
                reg_file[i] <= '0; // reset: every register starts at 0
            end
        end else if (wr_enable) begin
            reg_file[dst_reg] <= wr_data; // write only the selected register
        end
    end
    

endmodule