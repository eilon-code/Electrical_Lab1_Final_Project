module PixelOffsetCalc (
    input  logic [10:0] LeftX,
    input  logic [10:0] TopY,
    input  logic [10:0] pixelX,
    input  logic [10:0] pixelY,
	 output logic        negX,
    output logic        negY,
    output logic [10:0] offsetX,
    output logic [10:0] offsetY
);

    assign negX = (pixelX < LeftX);
    assign negY = (pixelY < TopY);

    assign offsetX = pixelX - LeftX;
    assign offsetY = pixelY - TopY;

endmodule
