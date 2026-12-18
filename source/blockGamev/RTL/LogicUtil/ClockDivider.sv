// ---------------------------------------------------------------------------
// ClockDivider - generates a 1-clock-cycle enable pulse (slowTick) every
// Divisor rising edges of clk (synchronous to clk, active-low resetN).
// ---------------------------------------------------------------------------
module ClockDivider #(
    parameter int Divisor = 1000   // number of clk cycles per slowTick (>= 1)
) (
    input  logic clk,
    input  logic resetN,
    output logic slowTick
);

    localparam int CNT_W = (Divisor > 1) ? $clog2(Divisor) : 1;
    localparam logic [CNT_W-1:0] MAX_VAL = (Divisor > 1) ? CNT_W'(Divisor - 1) : '0;

    logic [CNT_W-1:0] cnt_q;

    always_ff @(posedge clk or negedge resetN) begin
        if (!resetN) begin
            cnt_q <= '0;
        end else if (Divisor <= 1) begin
            cnt_q <= '0;
        end else if (cnt_q == MAX_VAL) begin
            cnt_q <= '0;
        end else begin
            cnt_q <= cnt_q + {{(CNT_W-1){1'b0}}, 1'b1};
        end
    end

    assign slowTick = (Divisor <= 1) ? 1'b1 : (cnt_q == MAX_VAL);

endmodule
