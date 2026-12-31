module BinaryToBCD_N #(
    parameter int W = 20,
    parameter int N = 6
) (
    input  logic [W-1:0]     bin_in,
    output logic [(4*N)-1:0] bcd_out,
    output logic             overflow
);
    localparam int BCD_W = 4 * N;

    always_comb begin
        logic [W-1:0]       shift_bin;
        logic [BCD_W-1:0]   shift_bcd;
        logic [3:0]         digit;
        logic [BCD_W-1:0]   max_bcd_val;
        int                 i, d;

        shift_bin = bin_in;
        shift_bcd = '0;

        for (i = 0; i < W; i++) begin
            // Add 3 to each BCD digit >= 5 before shifting left
            for (d = 0; d < N; d++) begin
                digit = shift_bcd[(4*d) +: 4];
                if (digit >= 4'd5) begin
                    shift_bcd[(4*d) +: 4] = digit + 4'd3;
                end
            end

            // Shift left by 1 bit from the binary input into the BCD register
            shift_bcd = {shift_bcd[BCD_W-2:0], shift_bin[W-1]};
            shift_bin = {shift_bin[W-2:0], 1'b0};
        end

        bcd_out = shift_bcd;

        // Detect overflow if W exceeds the maximum value representable by N BCD digits
        max_bcd_val = '0;
        if (W > (N * 4)) begin
            overflow = 1'b1;
        end else begin
            overflow = 1'b0;
        end
    end
endmodule
