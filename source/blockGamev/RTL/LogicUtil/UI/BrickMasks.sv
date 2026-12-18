// ---------------------------------------------------------------------------
// BrickMasks - instantiates the 4 brick bitmap masks and exposes their
// DrawRequest outputs for the current relative pixel offsets.
// ---------------------------------------------------------------------------
module BrickMasks
	import brick_masks_mif_pkg::*;
# (
	parameter int    SCALE_SHIFT = 0                       // 0: 1x, 1: 2x, 2: 4x, ...
) (
    input  logic               clk,
    input  logic               resetN,
    input  logic signed [10:0] offsetX,
    input  logic signed [10:0] offsetY,

    output logic               drawBroken,
    output logic               drawFull,
    output logic               drawMark,
	 output logic               drawBackground
);

    BitmapMask #(
        .MIF_FILE   (MASKS_MIF_FILE),
        .NUMWORDS   (MASKS_NUMWORDS),
        .BASE_ADDR  (BRICK_BACKGROUND_BASE),
        .MASK_W     (BRICK_BACKGROUND_W),
        .MASK_H     (BRICK_BACKGROUND_H),
        .SCALE_SHIFT(SCALE_SHIFT)
    ) u_background (
        .clk        (clk),
        .resetN     (resetN),
        .offsetX    (offsetX),
        .offsetY    (offsetY),
        .DrawRequest(drawBackground)
    );

    BitmapMask #(
        .MIF_FILE   (MASKS_MIF_FILE),
        .NUMWORDS   (MASKS_NUMWORDS),
        .BASE_ADDR  (BRICK_BROKEN_BASE),
        .MASK_W     (BRICK_BROKEN_W),
        .MASK_H     (BRICK_BROKEN_H),
        .SCALE_SHIFT(SCALE_SHIFT)
    ) u_broken (
        .clk        (clk),
        .resetN     (resetN),
        .offsetX    (offsetX),
        .offsetY    (offsetY),
        .DrawRequest(drawBroken)
    );

    BitmapMask #(
        .MIF_FILE   (MASKS_MIF_FILE),
        .NUMWORDS   (MASKS_NUMWORDS),
        .BASE_ADDR  (BRICK_FULL_BASE),
        .MASK_W     (BRICK_FULL_W),
        .MASK_H     (BRICK_FULL_H),
        .SCALE_SHIFT(SCALE_SHIFT)
    ) u_full (
        .clk        (clk),
        .resetN     (resetN),
        .offsetX    (offsetX),
        .offsetY    (offsetY),
        .DrawRequest(drawFull)
    );

    BitmapMask #(
        .MIF_FILE   (MASKS_MIF_FILE),
        .NUMWORDS   (MASKS_NUMWORDS),
        .BASE_ADDR  (BRICK_POWERUP_BASE),
        .MASK_W     (BRICK_POWERUP_W),
        .MASK_H     (BRICK_POWERUP_H),
        .SCALE_SHIFT(SCALE_SHIFT)
    ) u_mark (
        .clk        (clk),
        .resetN     (resetN),
        .offsetX    (offsetX),
        .offsetY    (offsetY),
        .DrawRequest(drawMark)
    );

endmodule
