// ---------------------------------------------------------------------------
// BrickColorPalette - maps brick type (up to 5 types) and mark type (up to
// 4 types) into 8-bit RGB color buses for BrickPixelColorDecoder.
// Assumes 8-bit color encoding [7:5]=R (3b), [4:2]=G (3b), [1:0]=B (2b).
// ---------------------------------------------------------------------------
module BrickColorPalette (
    input  logic [1:0] brickEnum,
    input  logic [1:0] markEnum,
    output logic [7:0] BrickBgdColor,
    output logic [7:0] MarkColor,
	 output logic [7:0] BrickColor
);

    // Helper: darkens an 8-bit [RRR_GGG_BB] color by shifting each channel right
    function automatic logic [7:0] darken_rgb8(input logic [7:0] c);
        logic [2:0] r, g;
        logic [1:0] b;
        r = c[7:5] >> 1;
        g = c[4:2] >> 1;
        b = c[1:0] >> 1;
        darken_rgb8 = {r, g, b};
    endfunction

    always_comb begin
        unique case (brickEnum)
            3'd0:    BrickColor = 8'b111_000_00; // type 0: red
            3'd1:    BrickColor = 8'b000_111_00; // type 1: green
            3'd2:    BrickColor = 8'b000_000_11; // type 2: blue
            3'd3:    BrickColor = 8'b111_000_11; // type 3: magenta
            default: BrickColor = 8'b100_100_10; // default: grey (medium)
        endcase

        BrickBgdColor = darken_rgb8(BrickColor);

        unique case (markEnum)
            2'd0:    MarkColor = 8'b111_111_11; // mark 0: white
            2'd1:    MarkColor = 8'b000_111_11; // mark 1: cyan
            2'd2:    MarkColor = 8'b111_111_00; // mark 2: yellow
            2'd3:    MarkColor = 8'b101_000_11; // mark 3: purple
            default: MarkColor = 8'b111_111_11; // default: white
        endcase
    end

endmodule
