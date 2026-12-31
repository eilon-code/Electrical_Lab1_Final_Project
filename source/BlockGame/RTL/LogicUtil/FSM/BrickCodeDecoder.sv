module BrickCodeDecoder (
    input  logic        clk,
    input  logic        resetN,
    input  logic        loadN,
    input  logic [6:0]  initCode,   // [6]=brickAlive, [5:4]=brickType, [3]=hasSecondLife, [2]=hasPowerUp, [1:0]=powerUpCode
    input  logic [10:0] initLeftX,
    input  logic [10:0] initTopY,

    output logic [1:0]  brickColorEnum,
	 output logic [1:0]  powerUpCode,
	 output logic 			resetN_FSM,
	 output logic [2:0]  brickStats,
    output logic [10:0] leftX,
    output logic [10:0] topY
);

	 logic isAlive;
	 assign isAlive = initCode[6];
	 
	 logic        brickAlive;
	 logic		  hasSecondLife;
    logic        hasPowerUp;
	 
	 assign brickStats = {brickAlive, hasSecondLife, hasPowerUp};
	 assign resetN_FSM = loadN && resetN;

    always_ff @(posedge clk or negedge resetN) begin
        if (!resetN) begin
            brickAlive     <= 1'b0;
            brickColorEnum <= 2'd0;
				hasSecondLife	<= 1'b0;
            hasPowerUp     <= 1'b0;
            powerUpCode    <= 2'd0;
            leftX          <= 11'd0;
            topY           <= 11'd0;
        end else if (!loadN) begin
            brickAlive     <= isAlive;
            if (isAlive) begin
                brickColorEnum <= initCode[5:4];
					 hasSecondLife	 <= initCode[3];
                hasPowerUp     <= initCode[2];
                powerUpCode    <= initCode[1:0];
                leftX          <= initLeftX;
                topY           <= initTopY;
            end else begin
                brickColorEnum <= 2'd0;
					 hasSecondLife	 <= 1'b0;
                hasPowerUp     <= 1'b0;
                powerUpCode    <= 2'd0;
                leftX          <= 11'd0;
                topY           <= 11'd0;
            end
        end
    end

endmodule
