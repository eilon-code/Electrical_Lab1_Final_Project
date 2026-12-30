

module PaddleBitMap (
					input	logic	clk,
					input	logic	resetN,
					input logic	[10:0] offsetX,// offset from top left  position 
					input logic	[10:0] offsetY,
					input	logic	insideRectangle, //input that the pixel is within a bracket
					input logic [10:0] paddleHalfLength,
					input logic [10:0] paddleHalfHeight,
					
					output	logic	drawingRequest, //output that the pixel should be dispalyed 
					output	logic	[7:0] RGBout  //rgb value from the bitmap 
);

localparam logic [10:0] cutoffOffset = 11'd4;

always_ff @ (posedge clk or negedge resetN) begin
	if (!resetN) begin
		drawingRequest <= 1'b0;
		RGBout <= 8'b0;
	end
	
	else begin
		RGBout <= 7'b10010000;
		/*if ((offsetX + offsetY < cutoffOffset) || ((paddleHalfLength << 1) - offsetX + offsetY < cutoffOffset)
				|| (offsetX + (paddleHalfHeight << 1) - offsetY > cutoffOffset)
				|| ((paddleHalfLength << 1) - offsetX + (paddleHalfHeight << 1) - offsetY > cutoffOffset))
			drawingRequest <= 1'b1;
		else
			drawingRequest <= 1'b0;*/
		drawingRequest <= insideRectangle;
	end
end

endmodule
