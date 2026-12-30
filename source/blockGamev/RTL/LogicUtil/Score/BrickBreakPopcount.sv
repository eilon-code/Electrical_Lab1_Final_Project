module BrickBreakPopcount #(
    parameter int M = 5,
    parameter int N = 7
) (
    input  logic                        clk,
    input  logic                        resetN,
    input  logic [(M*N)-1:0]            fullBreakVec,
    input  logic [(M*N)-1:0]            halfBreakVec,
    output logic [$clog2(M*N+1)-1:0]    fullCount,
    output logic [$clog2(M*N+1)-1:0]    halfCount
);
    localparam int TOTAL = M * N;
    localparam int CNT_W = $clog2(TOTAL + 1);

    logic [CNT_W-1:0] full_next;
    logic [CNT_W-1:0] half_next;

    always_comb begin
        full_next = '0;
        half_next = '0;
        for (int i = 0; i < TOTAL; i++) begin
            full_next = full_next + CNT_W'(fullBreakVec[i]);
            half_next = half_next + CNT_W'(halfBreakVec[i]);
        end
    end

    always_ff @(posedge clk or negedge resetN) begin
        if (!resetN) begin
            fullCount <= '0;
            halfCount <= '0;
        end else begin
            fullCount <= full_next;
            halfCount <= half_next;
        end
    end
endmodule
