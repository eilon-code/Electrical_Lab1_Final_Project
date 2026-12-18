module Pack3ToBus (
	input  logic       LSB,
	input  logic		 Middle,
   input  logic       MSB,
   output logic [2:0] BUS
);
   assign BUS = {MSB, Middle, LSB};
endmodule
