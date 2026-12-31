

module Paddle_LengthTimer (
						input logic SOF,
						input logic resetN,
						input logic enableTimer,
						input logic changeTimerSpeed,
						input logic [5:0] newTimerSpeed,
						input logic loadLength,
						input logic [10:0] newLength,
						
						output logic [10:0] length,
						output logic atMinimalLength
);

localparam logic [10:0] defaultLength = 11'd63;
localparam logic [10:0] defaultTimerSpeed = 6'b0;
localparam logic [10:0] minimalLength = 11'd15;

logic [5:0] timerSpeed; // how many frames to lose a pixel
logic [5:0] timer;

always_ff @ (posedge SOF or negedge resetN) begin
	if(!resetN) begin
		length <= defaultLength;
		atMinimalLength <= 1'b0;
		timer <= 6'd0;
		timerSpeed <= defaultTimerSpeed;
	end
	
	else begin
		if(loadLength) begin
			length <= newLength;
			timer <= 6'd0;
		end
		if (changeTimerSpeed) begin
			timerSpeed <= newTimerSpeed;
			timer <= 6'd0;
		end
		if (enableTimer && (length > minimalLength)) begin
			if (timer < timerSpeed)
				timer <= timer + 1;
			else begin
				timer <= 6'd0;
				length <= length - 1;
			end
		end
	end
end

endmodule
