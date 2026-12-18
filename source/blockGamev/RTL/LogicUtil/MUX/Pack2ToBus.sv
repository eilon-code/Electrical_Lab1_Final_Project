module Pack2ToBus (
	input  logic       LSB,
   input  logic       MSB,
   output logic [1:0] BUS
);
   assign BUS = {MSB, LSB};
endmodule
