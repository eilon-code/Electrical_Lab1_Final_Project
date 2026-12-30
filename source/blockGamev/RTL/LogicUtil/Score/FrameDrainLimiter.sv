module FrameDrainLimiter #(
    parameter int DATA_W = 32,
    parameter int D      = 100
) (
    input  logic              clk,
    input  logic              resetN,
    input  logic              frameTick,     // 1-clk pulse once per frame
    input  logic [DATA_W-1:0] pointsIn,      // points added this frame (count * weight)
    output logic [DATA_W-1:0] drainedOut,    // min(pool + pointsIn, D) on frameTick
    output logic              drainedValid   // 1-clk pulse aligned with drainedOut
);
    localparam logic [DATA_W-1:0] D_VAL = DATA_W'(D);

    logic [DATA_W-1:0] pool_q;
    logic [DATA_W-1:0] available;
	 
	 assign available = pool_q + pointsIn;

    always_comb begin
        if (available >= D_VAL) begin
            drainedOut = D_VAL;
        end else begin
            drainedOut = available;
        end
    end

    always_ff @(posedge clk or negedge resetN) begin
        if (!resetN) begin
            pool_q       <= '0;
            drainedValid <= 1'b0;
        end else begin
            drainedValid <= 1'b0;
            if (frameTick) begin
                pool_q       <= available - drainedOut;
                drainedValid <= 1'b1;
            end
        end
    end
endmodule
