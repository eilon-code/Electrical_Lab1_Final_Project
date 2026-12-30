module Mux4x1_8bit (
    input  logic [7:0] d0,
    input  logic [7:0] d1,
    input  logic [7:0] d2,
    input  logic [7:0] d3,
	 input  logic [1:0] sel,        // {S1, S0}
    output logic [7:0] q
);

    always_comb begin
        begin
            unique case (sel)
                2'd0:    q = d0;
                2'd1:    q = d1;
                2'd2:    q = d2;
                2'd3:    q = d3;
                default: q = 8'h00;
            endcase
        end
    end

endmodule
