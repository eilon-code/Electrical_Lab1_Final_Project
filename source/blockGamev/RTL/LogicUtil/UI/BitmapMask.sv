// ---------------------------------------------------------------------------
// BitmapMask - one boolean bitmap read from an on-chip ROM (1 bit per word).
//
// The ROM is a .mif that may hold several bitmaps back to back (see the
// editor's "Export > Mask ROM"). Every instance selects ONE bitmap inside it
// with BASE_ADDR / MASK_W / MASK_H. Pixel (x, y) of a bitmap is stored at
//
//     BASE_ADDR + y * MASK_W + x          (row by row, x = 0 first)
//
// Ports
//   offsetX/offsetY  screen position relative to the bitmap's top-left corner,
//                    i.e.  pixelX - bitmapX  (signed: negative = left/above).
//   DrawRequest      1 when that position is on a set pixel of the bitmap.
//                    0 anywhere outside the bitmap's rectangle.
//
// Scaling: with SCALE_SHIFT = s every ROM pixel covers 2**s x 2**s screen
// pixels, so the bitmap is drawn (MASK_W << s) x (MASK_H << s) pixels large.
//
// LATENCY: DrawRequest answers the offsets that were applied 2 clock cycles
// earlier (ROM address register + output register):
//
//   before edge 1 : offsetX/offsetY applied; in_bounds and address are
//                   combinational
//   edge 1        : ROM latches the address, in_bounds_q <= in_bounds
//   before edge 2 : ROM output and in_bounds_q describe that same pixel
//   edge 2        : DrawRequest <= in_bounds_q & ROM output
//   after edge 2  : DrawRequest is valid
//
// The parent must compensate (e.g. feed offsets for the pixel that is 2 clocks
// ahead, or delay its other pixel-synchronous signals by 2 clocks).
// ---------------------------------------------------------------------------
module BitmapMask #(
    parameter string MIF_FILE    = "brick_masks32x16.mif", // 1-bit-wide .mif file
    parameter int    NUMWORDS    = 2048,                   // DEPTH of that .mif (number of ROM words)
    parameter int    BASE_ADDR   = 0,                      // ROM address of this bitmap's pixel (0,0)
    parameter int    MASK_W      = 32,                     // bitmap width in ROM pixels
    parameter int    MASK_H      = 16,                     // bitmap height in ROM pixels
    parameter int    SCALE_SHIFT = 0                       // 0: 1x, 1: 2x, 2: 4x, ...
) (
    input  logic               clk,
    input  logic               resetN,
    input  logic signed [10:0] offsetX,
    input  logic signed [10:0] offsetY,
    output logic               DrawRequest
);

    // ---- derived constants -------------------------------------------------
    localparam int LATENCY = 2;                                  // for documentation only
    localparam int ADDR_W  = (NUMWORDS > 1) ? $clog2(NUMWORDS) : 1;
    localparam int EFF_W   = MASK_W << SCALE_SHIFT;              // size on screen
    localparam int EFF_H   = MASK_H << SCALE_SHIFT;

    localparam logic [ADDR_W-1:0] BASE   = ADDR_W'(BASE_ADDR);
    localparam logic [ADDR_W-1:0] STRIDE = ADDR_W'(MASK_W);

    // ---- signals -----------------------------------------------------------------
    logic              in_bounds;     // offset lies inside the (scaled) rectangle
    logic              in_bounds_q;   // in_bounds delayed to line up with the ROM output
    logic [10:0]       x_pix, y_pix;  // ROM-pixel coordinates (valid when in_bounds)
    logic [ADDR_W-1:0] x_idx, y_idx;
    logic [ADDR_W-1:0] address;
    logic              mask_bit;      // ROM output (1 clock after the address)

    // 1) bounding box on the screen. offsets are signed, so negative = outside.
    assign in_bounds = (offsetX >= 0) && (offsetX < EFF_W) &&
                       (offsetY >= 0) && (offsetY < EFF_H);

    // 2) screen pixel -> ROM pixel (divide by 2**SCALE_SHIFT). Inside the box the
    //    offsets are non-negative, so a plain shift is exact. Outside, use 0 so
    //    the ROM address always stays inside the ROM.
    assign x_pix = in_bounds ? (offsetX[10:0] >> SCALE_SHIFT) : 11'd0;
    assign y_pix = in_bounds ? (offsetY[10:0] >> SCALE_SHIFT) : 11'd0;

    assign x_idx = ADDR_W'(x_pix);
    assign y_idx = ADDR_W'(y_pix);

    // 3) row-major address, same layout as the .mif
    assign address = BASE + y_idx * STRIDE + x_idx;

    // 4) ROM with a registered address (maps to a block RAM) and a plain output
    lpm_rom #(
        .LPM_WIDTH             (1),
        .LPM_WIDTHAD           (ADDR_W),
        .LPM_NUMWORDS          (NUMWORDS),
        .LPM_FILE              (MIF_FILE),
		  .LPM_TYPE               ("LPM_ROM"),
		  .LPM_ADDRESS_CONTROL    ("REGISTERED"), 
		  .LPM_OUTDATA            ("UNREGISTERED"), 
		  .AUTO_CARRY_CHAINS      ("ON"),
		  .AUTO_CASCADE_BUFFERS   ("ON"),
		  .INTENDED_DEVICE_FAMILY ("Cyclone V")  
    ) rom_inst (
        .address (address),
        .inclock (clk),
        .q       (mask_bit)
    );

    // 5) The ROM output belongs to the address of the PREVIOUS clock, so the
    //    bounds flag must be delayed by one clock before it is combined with it.
    always_ff @(posedge clk or negedge resetN) begin
        if (!resetN) begin
            in_bounds_q <= 1'b0;
            DrawRequest <= 1'b0;
        end else begin
            in_bounds_q <= in_bounds;
            DrawRequest <= in_bounds_q & mask_bit;
        end
    end

endmodule
