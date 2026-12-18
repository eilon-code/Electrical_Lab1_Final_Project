// ---------------------------------------------------------------------------
// HitDetectionMatrix - combinational circle-vs-matrix-of-rectangles hit
// detector for an M x N grid (M rows, N columns).
// Each rectangle (r, c) has top-left at:
//   baseX + c * stepX, baseY + r * stepY
// and dimensions W x H.
// ---------------------------------------------------------------------------
module HitDetectionMatrix #(
    parameter int COORD_W = 12, // signed coordinate width
    parameter int M       = 4,  // number of rows
    parameter int N       = 8   // number of columns
) (
    input  logic signed [COORD_W-1:0] ballX,
    input  logic signed [COORD_W-1:0] ballY,
    input  logic signed [COORD_W-1:0] R,
    input  logic signed [COORD_W-1:0] baseX,
    input  logic signed [COORD_W-1:0] baseY,
    input  logic signed [COORD_W-1:0] stepX,
    input  logic signed [COORD_W-1:0] stepY,
    input  logic signed [COORD_W-1:0] W,
    input  logic signed [COORD_W-1:0] H,

    output logic [M-1:0][N-1:0]       hit,
    output logic [M-1:0][N-1:0]       hitTopLeft,
    output logic [M-1:0][N-1:0]       hitTopRight,
    output logic [M-1:0][N-1:0]       hitBottomLeft,
    output logic [M-1:0][N-1:0]       hitBottomRight,
    output logic [M-1:0][N-1:0]       hitLeft,
    output logic [M-1:0][N-1:0]       hitTop,
    output logic [M-1:0][N-1:0]       hitRight,
    output logic [M-1:0][N-1:0]       hitBottom
);

    genvar r, c;
    generate
        for (r = 0; r < M; r++) begin : gen_row
            for (c = 0; c < N; c++) begin : gen_col
                logic signed [COORD_W:0] rect_x, rect_y;
                logic signed [COORD_W:0] rel_x, rel_y;
                logic signed [COORD_W:0] b_x, b_y, s_x, s_y;

                always_comb begin
                    b_x = {ballX[COORD_W-1], ballX};
                    b_y = {ballY[COORD_W-1], ballY};
                    s_x = {stepX[COORD_W-1], stepX};
                    s_y = {stepY[COORD_W-1], stepY};

                    rect_x = {baseX[COORD_W-1], baseX} + (c * s_x);
                    rect_y = {baseY[COORD_W-1], baseY} + (r * s_y);

                    rel_x = b_x - rect_x;
                    rel_y = b_y - rect_y;
                end

                HitDetection #(
                    .COORD_W(COORD_W + 1)
                ) u_cell_hit (
                    .x              (rel_x),
                    .y              (rel_y),
                    .R              ({R[COORD_W-1], R}),
                    .W              ({W[COORD_W-1], W}),
                    .H              ({H[COORD_W-1], H}),
                    .hit            (hit[r][c]),
                    .hitTopLeft     (hitTopLeft[r][c]),
                    .hitTopRight    (hitTopRight[r][c]),
                    .hitBottomLeft  (hitBottomLeft[r][c]),
                    .hitBottomRight (hitBottomRight[r][c]),
                    .hitLeft        (hitLeft[r][c]),
                    .hitTop         (hitTop[r][c]),
                    .hitRight       (hitRight[r][c]),
                    .hitBottom      (hitBottom[r][c])
                );
            end
        end
    endgenerate

endmodule
