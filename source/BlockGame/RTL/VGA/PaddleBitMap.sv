

module PaddleBitMap (
					input	logic	clk,
					input	logic	resetN,
					input logic	[10:0] offsetX,// offset from top left  position 
					input logic	[10:0] offsetY,
					input	logic	insideRectangle, //input that the pixel is within a bracket
					input logic [10:0] paddleHalfLength,
					
					output	logic	drawingRequest, //output that the pixel should be dispalyed 
					output	logic	[7:0] RGBout  //rgb value from the bitmap 
);

parameter logic [10:0] paddleHalfHeight = 11'd10;
logic [10:0] paddleLength;
assign paddleLength = (paddleHalfLength << 1);

always_ff @ (posedge clk or negedge resetN) begin
	if (!resetN) begin
		drawingRequest <= 1'b0;
		RGBout <= 8'b0;
	end
	
	else begin
		RGBout <= 8'b11111100;
		if (insideRectangle && (((offsetX >= paddleHalfHeight) && (offsetX <= paddleLength-paddleHalfHeight))
				|| ((offsetX < paddleHalfHeight) && ((offsetX-paddleHalfHeight)*(offsetX-paddleHalfHeight)+(offsetY-paddleHalfHeight)*(offsetY-paddleHalfHeight) < paddleHalfHeight*paddleHalfHeight))
				|| ((offsetX > paddleLength - paddleHalfHeight) && ((offsetX+paddleHalfHeight-paddleLength)*(offsetX+paddleHalfHeight-paddleLength)+(offsetY-paddleHalfHeight)*(offsetY-paddleHalfHeight) < paddleHalfHeight*paddleHalfHeight))))
			drawingRequest <= 1'b1;
		else
			drawingRequest <= 1'b0;
	end
end

endmodule
