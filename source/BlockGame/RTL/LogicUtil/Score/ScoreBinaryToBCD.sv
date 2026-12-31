module ScoreBinaryToBCD #(
    parameter int W = 20
) (
    input  logic [W-1:0] bin_in,
    output logic [3:0]   bcd0,
    output logic [3:0]   bcd1,
    output logic [3:0]   bcd2,
    output logic [3:0]   bcd3,
    output logic [3:0]   bcd4,
    output logic [3:0]   bcd5,
    output logic         overflow
);
    localparam int NUM_DIGITS = 6;
    localparam int BUS_W      = 4 * NUM_DIGITS;

    logic [BUS_W-1:0] bcd_bus;

    BinaryToBCD_N #(
        .W(W),
        .N(NUM_DIGITS)
    ) u_bcd_generic (
        .bin_in(bin_in),
        .bcd_out(bcd_bus),
        .overflow(overflow)
    );

    assign bcd0 = bcd_bus[3:0];
    assign bcd1 = bcd_bus[7:4];
    assign bcd2 = bcd_bus[11:8];
    assign bcd3 = bcd_bus[15:12];
    assign bcd4 = bcd_bus[19:16];
    assign bcd5 = bcd_bus[23:20];
endmodule
