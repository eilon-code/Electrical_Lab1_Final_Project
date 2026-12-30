module Replicate1To8 (
    input  logic       in_bit,
    output logic [7:0] out_bus
);
    assign out_bus = {8{in_bit}};
endmodule
