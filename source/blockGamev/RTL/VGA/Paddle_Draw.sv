//-- Alex Grinshpun Apr 2017
//-- Dudy Nov 13 2017
// System-Verilog Alex Grinshpun May 2018
// New coding convention dudy December 2018
// (c) Technion IIT, Department of Electrical Engineering 2025 


module Paddle_Draw (	
					input		logic	clk,
					input		logic	resetN,
					input 	logic signed	[10:0] pixelX,//  current VGA pixel 
					input 	logic signed	[10:0] pixelY,
					input 	logic signed	[10:0] midX, //position on the screen 
					input logic [10:0] pedalHalfLength,
					
					output 	logic	[10:0] offsetX,// offset inside bracket from top left position 
					output 	logic	[10:0] offsetY,
					output	logic	drawingRequest, // indicates pixel inside the bracket
					output	logic	[7:0]	 RGBout //optional color output for mux 
);

parameter  int PEDAL_HEIGHT_Y = 450; //pedal height from y=0
parameter PEDAL_HALF_WIDTH_Y = 10; //pedal half width - difference between Y edges
parameter  logic [7:0] OBJECT_COLOR = 8'h03 ; 
localparam logic [7:0] TRANSPARENT_ENCODING = 8'hFF ;// bitmap  representation for a transparent pixel 


int leftX;
int rightX ; //coordinates of the sides  
int topY;
int bottomY ;
logic insideBracket ; 

//////////--------------------------------------------------------------------------------------------------------------=
// Calculate object right  & bottom  boundaries
assign leftX = (midX - pedalHalfLength);
assign rightX	= (midX + pedalHalfLength);
assign topY	= (PEDAL_HEIGHT_Y - PEDAL_HALF_WIDTH_Y);
assign bottomY	= (PEDAL_HEIGHT_Y + PEDAL_HALF_WIDTH_Y);
assign	insideBracket  = 	 ( (pixelX  >= leftX) &&  (pixelX < rightX) // math is made with SIGNED variables  
						   && (pixelY  >= topY) &&  (pixelY < bottomY) )  ; // as the top left position can be negative
		


//////////--------------------------------------------------------------------------------------------------------------=
always_ff@(posedge clk or negedge resetN)
begin
	if(!resetN) begin
		RGBout			<=	8'b0;
		drawingRequest	<=	1'b0;
	end
	else begin 
		// DEFUALT outputs
	      RGBout <= TRANSPARENT_ENCODING ; // so it will not be displayed 
			drawingRequest <= 1'b0 ;// transparent color 
			offsetX	<= 0; //no offset
			offsetY	<= 0; //no offset
	
 
		if (insideBracket) // test if it is inside the rectangle 
		begin 
			RGBout  <= OBJECT_COLOR ;	// colors table 
			drawingRequest <= 1'b1 ;
			offsetX	<= (pixelX - leftX); //calculate relative offsets from top left corner allways a positive number 
			offsetY	<= (pixelY - topY);
		end 
		

		
	end
end 
endmodule 