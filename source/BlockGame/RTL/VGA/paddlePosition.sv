//used to control the position of the paddle

module paddle_position (
	input logic startOfFrame,
	input logic resetN,
	input logic [3:0] keyPad,
	input logic keyPadValid,
	input logic [10:0] paddleHalfLength,
	
	output logic [10:0] paddle_midX
);

parameter logic [10:0] paddle_startX = 288;
parameter logic [7:0] paddle_speed = 30;
parameter logic [1:0] scaler = 3;
parameter logic [10:0] paddle_borderDistance = 10;

logic [10+scaler:0] paddle_prescaledX;

assign paddle_midX = (paddle_prescaledX >> scaler);

always_ff @(posedge startOfFrame or negedge resetN) begin
	if (resetN == 1'b0) begin
		paddle_prescaledX <= (paddle_startX << scaler);
	end
	
	else if(keyPadValid) begin
		if (keyPad == 4 && paddle_midX - paddleHalfLength > paddle_borderDistance) begin //left
			paddle_prescaledX <= paddle_prescaledX - paddle_speed;
		end
		else if (keyPad == 6 && paddle_midX + paddleHalfLength < 639 - paddle_borderDistance) begin //right
			paddle_prescaledX <= paddle_prescaledX + paddle_speed;
		end
	end
end

endmodule
