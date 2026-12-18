

module Paddle_LengthTimer (
						input logic clk, // actually start of frame
						input logic resetN,
						input logic enableTimer,
						input logic changeTimerSpeed,
						input logic [5:0] newTimerSpeed, // how much does the paddle length lose per frame
						input logic loadLength,
						input logic [10:0] newLength,
						
						output logic [10:0] length
);

assign length = 11'd100;

endmodule
