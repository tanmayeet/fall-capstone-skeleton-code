// eventually, you'll need to append to this some way of writing instruction memory via spi slave; 
// for now, you can use initial begin to load instructions in at the start of execution.
module imem #(
    parameter IMEM_SIZE = 4
)(
    input logic [$clog2(IMEM_SIZE)-1:0] pc, // 2-bit value for PC
    output logic [7:0] instruction // instructions are 8 bits
);

    // 4-deep array of 8-bit instructions
    logic [7:0] imem_reg [0:IMEM_SIZE-1];

    // initialize instruction memory, change to SPI slave later
    initial begin // executed once at the beginning
        for (int i = 0; i < IMEM_SIZE; i++) begin
            imem_reg[i] = '0; // don't use assign which is continuous assignment
        end
    end

    assign instruction = imem_reg[pc]; // asynchronous so that when PC changes, instruction is available without waiting for another clock edge

endmodule