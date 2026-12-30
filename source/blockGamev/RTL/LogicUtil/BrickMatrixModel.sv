// ---------------------------------------------------------------------------
// BrickMatrixModel - instantiates an M x N grid of BrickModel instances
// and distributes per-brick 7-bit initial codes from BrickCodeInitBus.
// Top 3 outputs are bitwise-ORed across all bricks.
// Bottom 2 outputs are packed into buses of size M*N (1 bit and 2 bits/brick).
// ---------------------------------------------------------------------------
module BrickMatrixModel #(
    parameter int          M       = 5,
    parameter int          N       = 7,
    parameter logic [10:0] STEP_X  = 11'd64, // horizontal pitch between bricks
    parameter logic [10:0] STEP_Y  = 11'd32  // vertical pitch between bricks
) (
    input  logic                 clk,
    input  logic                 resetN,
    input  logic                 SOF,
    input  logic                 loadN,
    input  logic [(M*N*7)-1:0]   BrickCodeInitBus,
    input  logic [10:0]          LeftX,
    input  logic [10:0]          TopY,
    input  logic [10:0]          VGA_PixelX,
    input  logic [10:0]          VGA_PixelY,
    input  logic                 PixelCollisionWithBall,

    output logic [7:0]           BricksRGB,
    output logic                 BrickDrawingRequest,
    output logic                 BrickCollisionRequest,
	 output logic [(M*N)-1:0]     ScoreShutterFull,
	 output logic [(M*N)-1:0]     ScoreShutterHalf,
    output logic [(M*N)-1:0]     DropPowerUp,
    output logic [(2*M*N)-1:0]   PowerUpCode
);

    localparam int NUM_BRICKS = M * N;

    logic [7:0]         cell_rgb       [0:NUM_BRICKS-1];
    logic               cell_draw_req  [0:NUM_BRICKS-1];
    logic               cell_col_req   [0:NUM_BRICKS-1];
	 logic               cell_shutter_f [0:NUM_BRICKS-1];
	 logic               cell_shutter_h [0:NUM_BRICKS-1];
	 logic               cell_drop_pu   [0:NUM_BRICKS-1];
    logic [1:0]         cell_pu_code   [0:NUM_BRICKS-1];

    genvar r, c;
    generate
        for (r = 0; r < M; r++) begin : gen_row
            for (c = 0; c < N; c++) begin : gen_col
                localparam int IDX = (r * N) + c;

                logic [10:0] brick_left_x;
                logic [10:0] brick_top_y;
                logic [6:0]  brick_code_init;

                always_comb begin
                    brick_left_x    = LeftX + (11'(c) * STEP_X);
                    brick_top_y     = TopY  + (11'(r) * STEP_Y);
                    brick_code_init = BrickCodeInitBus[IDX*7 +: 7];
                end

                BrickModel u_brick (
                    .clk                    (clk),
                    .resetN                 (resetN),
                    .SOF                    (SOF),
                    .loadN                   (loadN),
                    .BrickCode              (brick_code_init),
                    .LeftX                  (brick_left_x),
                    .TopY                   (brick_top_y),
                    .VGA_PixelX             (VGA_PixelX),
                    .VGA_PixelY             (VGA_PixelY),
                    .PixelCollisionWithBall (PixelCollisionWithBall),
                    .BricksRGB              (cell_rgb[IDX]),
                    .BrickDrawingRequest    (cell_draw_req[IDX]),
                    .BrickCollisionRequest  (cell_col_req[IDX]),
						  .destroyedFull			  (cell_shutter_f[IDX]),
						  .destroyedHalf			  (cell_shutter_h[IDX]),
                    .DropPowerUp            (cell_drop_pu[IDX]),
                    .PowerUpCode            (cell_pu_code[IDX])
                );
            end
        end
    endgenerate

    always_comb begin
        BricksRGB             = 8'd0;
        BrickDrawingRequest   = 1'b0;
        BrickCollisionRequest = 1'b0;

        for (int i = 0; i < NUM_BRICKS; i++) begin
            BricksRGB             = BricksRGB | cell_rgb[i];
            BrickDrawingRequest   = BrickDrawingRequest | cell_draw_req[i];
            BrickCollisionRequest = BrickCollisionRequest | cell_col_req[i];
				ScoreShutterFull[i]	 = cell_shutter_f[i];
				ScoreShutterHalf[i]	 = cell_shutter_h[i];
            DropPowerUp[i]        = cell_drop_pu[i];
            PowerUpCode[2*i +: 2] = cell_pu_code[i];
        end
    end

endmodule
