// ---------------------------------------------------------------------------
// HitDetection - combinational circle-vs-rectangle intersection test with
// explicit side and corner hit outputs.
// Circle center (x, y) is given relative to rectangle top-left (0, 0),
// with radius R. Rectangle spans [0..W] in X and [0..H] in Y.
// ---------------------------------------------------------------------------
module HitDetectionRect #(
    parameter int COORD_W = 12 // signed width >= 12 to safely hold offsets and R
) (
    input  logic signed [COORD_W-1:0] x,              // relative circle center X
    input  logic signed [COORD_W-1:0] y,              // relative circle center Y
    input  logic signed [COORD_W-1:0] R,              // circle radius (>= 0)
    input  logic signed [COORD_W-1:0] W,              // rectangle width (>= 0)
    input  logic signed [COORD_W-1:0] H,              // rectangle height (>= 0)

    output logic                      hit,            // any intersection with rectangle
    output logic                      hitTopLeft,     // corner (0, 0)
    output logic                      hitTopRight,    // corner (W, 0)
    output logic                      hitBottomLeft,  // corner (0, H)
    output logic                      hitBottomRight, // corner (W, H)
    output logic                      hitLeft,        // left edge x = 0
    output logic                      hitTop,         // top edge y = 0
    output logic                      hitRight,       // right edge x = W
    output logic                      hitBottom       // bottom edge y = H
);

    logic signed [COORD_W:0]   x_ext, y_ext, R_ext, W_ext, H_ext;
    logic signed [COORD_W:0]   dx_c, dy_c;
    logic signed [COORD_W:0]   ax_c, ay_c;

    logic [2*(COORD_W+1)-1:0]  dx2, dy2, r2;
    logic [2*(COORD_W+1):0]    dist2;

    logic                      valid_geom;
    logic                      in_rect_body;
    logic                      q_tl, q_tr, q_bl, q_br;
    logic                      corner_box_ok, corner_diamond_ok, corner_circle_hit;

    always_comb begin
        // Extend by 1 bit to prevent overflow on W+R, H+R, x-W, y-H
        x_ext = {x[COORD_W-1], x};
        y_ext = {y[COORD_W-1], y};
        R_ext = {R[COORD_W-1], R};
        W_ext = {W[COORD_W-1], W};
        H_ext = {H[COORD_W-1], H};

        valid_geom = (R_ext >= '0) && (W_ext >= '0) && (H_ext >= '0);

        // Inside rectangle body [0..W] x [0..H]
        in_rect_body = valid_geom &&
                       (x_ext >= '0) && (x_ext <= W_ext) &&
                       (y_ext >= '0) && (y_ext <= H_ext);

        // Edge hit checks (expanded by R along the normal axis, up to R along the tangent)
        hitLeft   = valid_geom && (x_ext < '0)     && (x_ext >= -R_ext) &&
                    (y_ext >= -R_ext) && (y_ext <= (H_ext + R_ext));

        hitRight  = valid_geom && (x_ext > W_ext)  && (x_ext <= (W_ext + R_ext)) &&
                    (y_ext >= -R_ext) && (y_ext <= (H_ext + R_ext));

        hitTop    = valid_geom && (y_ext < '0)     && (y_ext >= -R_ext) &&
                    (x_ext >= -R_ext) && (x_ext <= (W_ext + R_ext));

        hitBottom = valid_geom && (y_ext > H_ext)  && (y_ext <= (H_ext + R_ext)) &&
                    (x_ext >= -R_ext) && (x_ext <= (W_ext + R_ext));

        // Mutually exclusive outer corner quadrants
        q_tl = valid_geom && (x_ext < '0)    && (y_ext < '0);
        q_tr = valid_geom && (x_ext > W_ext) && (y_ext < '0);
        q_bl = valid_geom && (x_ext < '0)    && (y_ext > H_ext);
        q_br = valid_geom && (x_ext > W_ext) && (y_ext > H_ext);

        // Select delta to active corner (only 1 quadrant can be active at a time)
        if (q_tr) begin
            dx_c = x_ext - W_ext;
            dy_c = y_ext;
        end else if (q_bl) begin
            dx_c = x_ext;
            dy_c = y_ext - H_ext;
        end else if (q_br) begin
            dx_c = x_ext - W_ext;
            dy_c = y_ext - H_ext;
        end else begin // q_tl or default
            dx_c = x_ext;
            dy_c = y_ext;
        end

        ax_c = dx_c[COORD_W] ? -dx_c : dx_c;
        ay_c = dy_c[COORD_W] ? -dy_c : dy_c;

        corner_box_ok     = (ax_c <= R_ext) && (ay_c <= R_ext);
        corner_diamond_ok = ((ax_c + ay_c) <= R_ext);

        // Shared multipliers for corner distance check
        dx2   = dx_c * dx_c;
        dy2   = dy_c * dy_c;
        r2    = R_ext * R_ext;
        dist2 = {1'b0, dx2} + {1'b0, dy2};

        if (!valid_geom || !corner_box_ok)
            corner_circle_hit = 1'b0;
        else if (corner_diamond_ok)
            corner_circle_hit = 1'b1;
        else
            corner_circle_hit = (dist2 <= {1'b0, r2});

        hitTopLeft     = q_tl && corner_circle_hit;
        hitTopRight    = q_tr && corner_circle_hit;
        hitBottomLeft  = q_bl && corner_circle_hit;
        hitBottomRight = q_br && corner_circle_hit;

        hit = in_rect_body ||
              hitLeft || hitRight || hitTop || hitBottom ||
              hitTopLeft || hitTopRight || hitBottomLeft || hitBottomRight;
    end

endmodule
