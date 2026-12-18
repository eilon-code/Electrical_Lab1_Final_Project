
// (c) Technion IIT, Department of Electrical Engineering 2025 
//-- Alex Grinshpun Apr 2017
//-- Dudy Nov 13 2017
// SystemVerilog version Alex Grinshpun May 2018
// coding convention dudy December 2018

//-- Eyal Lev 31 Jan 2021

module objects_mux	(	
//		--------	Clock Input	 	
					input		logic	clk,
					input		logic	resetN,
		   // smiley 
					input		logic	BallDrawingRequest, // two set of inputs per unit
					input		logic	[7:0] BallRGB, 
					     
		  // add the box here 
				input logic PaddleDrawingRequest,
				input logic [7:0] PaddleRGB,
			  
			  
					input    logic BrickDrawingRequest,
					input		logic	[7:0] BrickRGB,   
		  ////////////////////////
		  // background   
					input		logic	[7:0] BackgroundRGB, 
					input		logic	BGDrawingRequest, 
					input		logic	[7:0] RGB_MIF, 
			  
				   output	logic	[7:0] RGBOut
);

always_ff@(posedge clk or negedge resetN) begin
	if(!resetN) begin
			RGBOut	<= 8'b0;
	end
	
	else begin
		if (BallDrawingRequest == 1'b1 )   
			RGBOut <= BallRGB;
		 
		else if (PaddleDrawingRequest == 1'b1 )   
			RGBOut <= PaddleRGB;

		else if (BrickDrawingRequest == 1'b1)
			RGBOut <= BrickRGB;

		else if (BGDrawingRequest == 1'b1)
				RGBOut <= BackgroundRGB ;
		else RGBOut <= RGB_MIF ;
	end 
end

endmodule


