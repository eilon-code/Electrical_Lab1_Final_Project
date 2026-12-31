module ScoreAccumulator #(
    parameter int SCORE_W = 32
) (
    input  logic               clk,
    input  logic               resetN,
    input  logic               addEn,
    input  logic [SCORE_W-1:0] delta,
    output logic [SCORE_W-1:0] score
);
    always_ff @(posedge clk or negedge resetN) begin
        if (!resetN) begin
            score <= '0;
        end else if (addEn) begin
            score <= score + delta;
        end
    end
endmodule
