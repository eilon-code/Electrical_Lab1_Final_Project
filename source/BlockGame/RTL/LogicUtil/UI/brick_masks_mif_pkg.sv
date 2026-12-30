// ---------------------------------------------------------------------------
// How to instantiate BitmapMask for bitmaps that already exist in a .mif.
//
// 1) Describe where every bitmap sits in the .mif ONCE, in a package.
//    The numbers come from the '-- name (WxH) base 0x...' comment above each
//    bitmap in the .mif (or from the editor's Mask ROM export dialog), and
//    NUMWORDS is the DEPTH line at the top of the .mif.
// 2) Instantiate with those constants - never with literal numbers - so a
//    change in the .mif is fixed in one place.
// ---------------------------------------------------------------------------

package brick_masks_mif_pkg;

    localparam string MASKS_MIF_FILE = "RTL/brick_masks32x16.mif";   // path relative to the Quartus project
    localparam int    MASKS_NUMWORDS = 2048;                			// DEPTH of the .mif

    localparam int BRICK_BACKGROUND_BASE = 'h000;
    localparam int BRICK_BACKGROUND_W    = 32;
    localparam int BRICK_BACKGROUND_H    = 16;

    localparam int BRICK_BROKEN_BASE     = 'h200;
    localparam int BRICK_BROKEN_W        = 32;
    localparam int BRICK_BROKEN_H        = 16;

    localparam int BRICK_FULL_BASE       = 'h400;
    localparam int BRICK_FULL_W          = 32;
    localparam int BRICK_FULL_H          = 16;

    localparam int BRICK_POWERUP_BASE    = 'h600;
    localparam int BRICK_POWERUP_W       = 32;
    localparam int BRICK_POWERUP_H       = 16;

endpackage

/*
// ---------------------------------------------------------------------------
// A) One brick: four masks that share the same offsets.
// ---------------------------------------------------------------------------
module BrickMasks
    import brick_masks_mif_pkg::*;
(
    input  logic               clk,
    input  logic               resetN,
    input  logic signed [10:0] offsetX,      // pixelX - brickX
    input  logic signed [10:0] offsetY,      // pixelY - brickY

    output logic               drawBackground,
    output logic               drawBroken,
    output logic               drawFull,
    output logic               drawMark
);

    BitmapMask #(
        .MIF_FILE   (MASKS_MIF_FILE),
        .NUMWORDS   (MASKS_NUMWORDS),
        .BASE_ADDR  (BRICK_BACKGROUND_BASE),
        .MASK_W     (BRICK_BACKGROUND_W),
        .MASK_H     (BRICK_BACKGROUND_H),
        .SCALE_SHIFT(0)
    ) u_background (.clk(clk), .resetN(resetN), .offsetX(offsetX), .offsetY(offsetY),
                    .DrawRequest(drawBackground));

    BitmapMask #(
        .MIF_FILE   (MASKS_MIF_FILE),
        .NUMWORDS   (MASKS_NUMWORDS),
        .BASE_ADDR  (BRICK_BROKEN_BASE),
        .MASK_W     (BRICK_BROKEN_W),
        .MASK_H     (BRICK_BROKEN_H),
        .SCALE_SHIFT(0)
    ) u_broken     (.clk(clk), .resetN(resetN), .offsetX(offsetX), .offsetY(offsetY),
                    .DrawRequest(drawBroken));

    BitmapMask #(
        .MIF_FILE   (MASKS_MIF_FILE),
        .NUMWORDS   (MASKS_NUMWORDS),
        .BASE_ADDR  (BRICK_FULL_BASE),
        .MASK_W     (BRICK_FULL_W),
        .MASK_H     (BRICK_FULL_H),
        .SCALE_SHIFT(0)
    ) u_full       (.clk(clk), .resetN(resetN), .offsetX(offsetX), .offsetY(offsetY),
                    .DrawRequest(drawFull));

    // Same 32x16 power-up mark, drawn twice as large (64x32 on screen).
    BitmapMask #(
        .MIF_FILE   (MASKS_MIF_FILE),
        .NUMWORDS   (MASKS_NUMWORDS),
        .BASE_ADDR  (BRICK_POWERUP_BASE),
        .MASK_W     (BRICK_POWERUP_W),
        .MASK_H     (BRICK_POWERUP_H),
        .SCALE_SHIFT(1)
    ) u_mark       (.clk(clk), .resetN(resetN), .offsetX(offsetX), .offsetY(offsetY),
                    .DrawRequest(drawMark));

endmodule


// ---------------------------------------------------------------------------
// B) Many bricks: one generate loop, same constants, per-brick offsets.
//    (The simple packed-array port layout below works in Quartus.)
// ---------------------------------------------------------------------------
module BrickMasksArray
    import brick_masks_mif_pkg::*;
#(
    parameter int N_BRICKS = 4
) (
    input  logic                        clk,
    input  logic                        resetN,
    input  logic [N_BRICKS-1:0][10:0]   offsetX,   // each element is a signed 11-bit value
    input  logic [N_BRICKS-1:0][10:0]   offsetY,
    output logic [N_BRICKS-1:0]         drawFull,
    output logic [N_BRICKS-1:0]         drawBroken
);

    for (genvar i = 0; i < N_BRICKS; i++) begin : g_brick

        BitmapMask #(
            .MIF_FILE   (MASKS_MIF_FILE),
            .NUMWORDS   (MASKS_NUMWORDS),
            .BASE_ADDR  (BRICK_FULL_BASE),
            .MASK_W     (BRICK_FULL_W),
            .MASK_H     (BRICK_FULL_H),
            .SCALE_SHIFT(0)
        ) u_full   (.clk(clk), .resetN(resetN), .offsetX(offsetX[i]), .offsetY(offsetY[i]),
                    .DrawRequest(drawFull[i]));

        BitmapMask #(
            .MIF_FILE   (MASKS_MIF_FILE),
            .NUMWORDS   (MASKS_NUMWORDS),
            .BASE_ADDR  (BRICK_BROKEN_BASE),
            .MASK_W     (BRICK_BROKEN_W),
            .MASK_H     (BRICK_BROKEN_H),
            .SCALE_SHIFT(0)
        ) u_broken (.clk(clk), .resetN(resetN), .offsetX(offsetX[i]), .offsetY(offsetY[i]),
                    .DrawRequest(drawBroken[i]));

    end

endmodule
*/
