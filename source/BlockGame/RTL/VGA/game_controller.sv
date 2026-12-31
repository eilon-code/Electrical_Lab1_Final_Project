
// game controller dudy Febriary 2020
// (c) Technion IIT, Department of Electrical Engineering 2021 
//updated --Eyal Lev 2021


module	game_controller	(	
			input	logic	clk,
			input	logic	resetN,
			input	logic	startOfFrame,  // short pulse every start of frame 30Hz 
			input	logic	BallDrawingRequest,
			input	logic	BorderDrawingRequest,
			input	logic	collision_request_brick,
			input logic PaddleDrawingRequest,
			input logic paddle_collision_request,
			
			output logic collision, // active in case of collision between two objects
			output logic SingleHitPulse, // critical code, generating A single pulse in a frame 		
			output logic collision_Ball_Brick,
			output logic collision_Ball_Paddle
);

logic flag ; // a semaphore to set the output only once per frame regardless of number of collisions 
logic collision_Ball_Border;

assign collision_Ball_Brick = BallDrawingRequest && collision_request_brick;
assign collision_Ball_Border = BallDrawingRequest && BorderDrawingRequest;
assign collision_Ball_Paddle = BallDrawingRequest && PaddleDrawingRequest && paddle_collision_request;

assign collision = collision_Ball_Brick || collision_Ball_Border || collision_Ball_Paddle;

always_ff@(posedge clk or negedge resetN)
begin
	if(!resetN) begin 
		flag	<= 1'b0;
		SingleHitPulse <= 1'b0 ; 
	end 
	else begin 
		SingleHitPulse <= 1'b0 ; // default 
		if(startOfFrame) 
			flag <= 1'b0 ; // reset for next time 		
		if (collision  && (flag == 1'b0)) begin 
			flag	<= 1'b1; // to enter only once 
			SingleHitPulse <= 1'b1 ; 
		end
	end
end

endmodule
