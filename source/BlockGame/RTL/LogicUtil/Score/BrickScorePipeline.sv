module BrickScorePipeline #(
   parameter int M = 5,
   parameter int N = 7,
   parameter int POINTS_FULL = 100,
   parameter int POINTS_HALF = 70,
   parameter int DRAIN_FULL  = 2,
   parameter int DRAIN_HALF  = 5,
   parameter int SCORE_W     = 32
) (
   input  logic               clk,
   input  logic               resetN,
   input  logic               frameTick,
	input  logic [(M*N)-1:0]   fullBreakVec,
   input  logic [(M*N)-1:0]   halfBreakVec,
   output logic [SCORE_W-1:0] fullScore,
   output logic [SCORE_W-1:0] halfScore,
   output logic [SCORE_W-1:0] totalScore
);
   localparam int TOTAL = M * N;
   localparam int CNT_W = $clog2(TOTAL + 1);
	
   logic [CNT_W-1:0]   fullCnt, halfCnt;
   logic [SCORE_W-1:0] fullPts, halfPts;
   logic [SCORE_W-1:0] fullDrained, halfDrained;
	logic               fullValid, halfValid;

   BrickBreakPopcount #(.M(M), .N(N)) u_pop (
		 .clk(clk),
		 .resetN(resetN),
       .fullBreakVec(fullBreakVec),
       .halfBreakVec(halfBreakVec),
       .fullCount(fullCnt),
       .halfCount(halfCnt)
   );

   assign fullPts = SCORE_W'(fullCnt) * SCORE_W'(POINTS_FULL);
   assign halfPts = SCORE_W'(halfCnt) * SCORE_W'(POINTS_HALF);

   FrameDrainLimiter #(.DATA_W(SCORE_W), .D(DRAIN_FULL)) u_drain_full (
       .clk(clk),
       .resetN(resetN),
       .frameTick(frameTick),
       .pointsIn(fullPts),
       .drainedOut(fullDrained),
       .drainedValid(fullValid)
   );

   FrameDrainLimiter #(.DATA_W(SCORE_W), .D(DRAIN_HALF)) u_drain_half (
       .clk(clk),
       .resetN(resetN),
       .frameTick(frameTick),
       .pointsIn(halfPts),
       .drainedOut(halfDrained),
       .drainedValid(halfValid)
   );

   ScoreAccumulator #(.SCORE_W(SCORE_W)) u_acc_full (
       .clk(clk),
       .resetN(resetN),
       .addEn(fullValid),
       .delta(fullDrained),
       .score(fullScore)
   );

   ScoreAccumulator #(.SCORE_W(SCORE_W)) u_acc_half (
       .clk(clk),
       .resetN(resetN),
       .addEn(halfValid),
       .delta(halfDrained),
       .score(halfScore)
   );

   assign totalScore = fullScore + halfScore;
endmodule
