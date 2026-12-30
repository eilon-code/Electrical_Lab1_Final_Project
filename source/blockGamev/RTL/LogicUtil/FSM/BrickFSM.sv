module BrickFSM (
    input  logic       clk,
    input  logic       slowCLK,
    input  logic       resetN,
	 input  logic[2:0]  brickStats,
    input  logic       collision,

    output logic       isBroken,
    output logic       enableDrawBrick,
    output logic       enableDrawMark,
    output logic       enableDraw,
    output logic       enableCollision,
    output logic       resetNClocks,
    output logic       dropPowerUp,
	 output logic		  destroyedFull,
	 output logic		  destroyedHalf
);

	 
    logic isAlive, hasSecondLife, hasPowerUp;
	 assign isAlive = brickStats[2];
	 assign hasSecondLife = brickStats[1];
	 assign hasPowerUp = brickStats[0];
	 
    typedef enum logic [2:0] {
        ST_INIT,
        ST_FULL,
        ST_BROKEN,
        ST_HAZARD_OFF,
        ST_HAZARD_ON,
        ST_DEMOLISHED,
        ST_DONE
    } state_t;

    state_t     state, next_state;
    logic [3:0] countdown_q, countdown_d;
    logic       resetClocks;

    always_ff @(posedge clk or negedge resetN) begin
        if (!resetN) begin
            state        <= ST_INIT;
            countdown_q  <= 4'd0;
            resetNClocks <= 1'b0;
        end else begin
            state        <= next_state;
            countdown_q  <= countdown_d;
            resetNClocks <= !resetClocks;
        end
    end

    always_comb begin
        // Default values from diagram
        next_state      = state;
        countdown_d     = countdown_q;
        isBroken        = 1'b0;
        enableDraw      = 1'b1;
        enableDrawBrick = 1'b1;
        enableDrawMark  = 1'b1;
        enableCollision = 1'b1;
        resetClocks     = 1'b1;
		  dropPowerUp     = 1'b0;
		  destroyedFull	= 1'b0;
		  destroyedHalf	= 1'b0;

        unique case (state)
            ST_INIT: begin
                enableDraw = 1'b0;
                if (isAlive)
                    next_state = ST_FULL;
                else
                    next_state = ST_DONE;
            end

            ST_FULL: begin
                if (collision) begin
						destroyedFull = 1'b1;
						resetClocks = 1'b0;
						if (hasSecondLife) begin
						  countdown_d = 4'd1;
						  next_state  = ST_BROKEN;
						 end
						 else begin
							countdown_d = 4'd1;
							next_state  = ST_DEMOLISHED;
						 end
                end
            end

            // Brick is broken and armed for the next collision
            ST_BROKEN: begin
                isBroken = 1'b1;
					 enableDrawMark  = hasPowerUp;
                if (collision) begin
						destroyedHalf = 1'b1;
						resetClocks = 1'b0;
						if (hasPowerUp) begin
                    countdown_d = 4'd3;
						  next_state  = ST_HAZARD_OFF;
						end
						else begin
                    countdown_d = 4'd1;
						  next_state  = ST_DEMOLISHED;
						end
                end
            end

            ST_HAZARD_OFF: begin
                enableDrawBrick = 1'b0;
                enableDrawMark  = 1'b0;
                enableCollision = 1'b0;
                resetClocks     = 1'b0;
                if (slowCLK) begin
                    countdown_d = countdown_q - 4'd1;
                    next_state  = ST_HAZARD_ON;
                end
            end

            ST_HAZARD_ON: begin
                enableDrawBrick = 1'b0;
                enableCollision = 1'b0;
                resetClocks     = 1'b0;
                if (slowCLK) begin
                    if (countdown_q > 4'd1) begin
                        next_state = ST_HAZARD_OFF;
                    end else begin
                        dropPowerUp = 1'b1;
                        next_state  = ST_DEMOLISHED;
                    end
                end
            end

            ST_DEMOLISHED: begin
                enableDrawBrick = 1'b0;
                enableDrawMark  = 1'b0;
                enableCollision = 1'b0;
                resetClocks     = 1'b0;
                if (slowCLK) begin
                    if (countdown_q > 4'd0) begin
                        countdown_d = countdown_q - 4'd1;
                    end else begin
                        next_state = ST_DONE;
                    end
                end
            end

            ST_DONE: begin
                enableDraw      = 1'b0;
                enableDrawBrick = 1'b0;
                enableDrawMark  = 1'b0;
                enableCollision = 1'b0;
            end

            default: begin
                next_state = ST_INIT;
            end
        endcase
    end

endmodule
