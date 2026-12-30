// ---------------------------------------------------------------------------
// BrickCodeInitMatrix - generates a 7-bit BrickCodeInit per brick in an
// M x N grid using a free-running fast-clock counter/LFSR, sampled only on
// a rising edge of `load`.
// ---------------------------------------------------------------------------
module BrickCodeInitMatrix #(
    parameter int M         = 4,
    parameter int N         = 8,
    parameter int CODE_W    = 7,
    parameter int RNG_W     = 16,
    parameter logic [RNG_W-1:0] SEED = 16'hACE1
) (
    input  logic                              clk,
    input  logic                              resetN,
    input  logic                              loadN,
    output logic [(M*N*CODE_W)-1:0]           brickCodeInitBus
);

    localparam int NUM_BRICKS = M * N;

    logic [RNG_W-1:0] lfsr_q, lfsr_next;
    logic [RNG_W-1:0] sampled_q;
    logic             loadN_q;
    logic             load_rise;
    logic             fb;

    // 16-bit maximal-length LFSR feedback (taps: 16, 14, 13, 11)
    always_comb begin
        fb        = lfsr_q[15] ^ lfsr_q[13] ^ lfsr_q[12] ^ lfsr_q[10];
        lfsr_next = {lfsr_q[RNG_W-2:0], fb};
        load_rise = !loadN && loadN_q;
    end

    always_ff @(posedge clk or negedge resetN) begin
        if (!resetN) begin
            lfsr_q    <= SEED;
            loadN_q    <= 1'b1;
            sampled_q <= SEED;
        end else begin
            lfsr_q <= lfsr_next;
            loadN_q <= loadN;

            if (load_rise) begin
                sampled_q <= lfsr_next;
            end
        end
    end

    // Derive distinct CODE_W-bit init value for each brick index [0 .. M*N-1]
    always_comb begin
        brickCodeInitBus = '0;
        for (int idx = 0; idx < NUM_BRICKS; idx++) begin
            logic [RNG_W-1:0] mixed;
            mixed = {sampled_q[(idx % RNG_W) +: 1], sampled_q} ^
                    (RNG_W'(idx * 2654435761)) ^
                    ((sampled_q << (idx % 7)) | (sampled_q >> ((RNG_W - (idx % 7)) % RNG_W)));
            brickCodeInitBus[idx*CODE_W +: CODE_W] = mixed[CODE_W-1:0];
        end
    end

endmodule
