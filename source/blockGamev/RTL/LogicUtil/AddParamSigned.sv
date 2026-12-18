// ---------------------------------------------------------------------------
// AddParamSigned - adds a signed parameter ADD_VAL to a signed W-bit input
// and returns a signed W-bit output ([W-1:0]).
// ---------------------------------------------------------------------------
module AddParamSigned #(
    parameter int W                        = 11,
    parameter logic signed [W-1:0] ADD_VAL = 1
) (
    input  logic signed [W-1:0]   in_val,
    output logic signed [W-1:0]   out_val
);

    logic signed [W:0] sum_ext;

    always_comb begin
        sum_ext = {{1{in_val[W-1]}}, in_val} + {{1{ADD_VAL[W-1]}}, ADD_VAL};
        out_val = sum_ext[W-1:0];
    end

endmodule
