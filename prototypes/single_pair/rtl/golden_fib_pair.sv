`timescale 1ns/1ps
// Native Fibonacci state register for a pair of golden quaternions.
// Each component is an integer-coefficient golden pair (a,b) representing
// (a+b*phi)/2^s. The 8 signed coefficients encode four quaternion components.
// op 0 HOLD, 1 LOAD, 2 FWD: (A,B)->(B,A+B), 3 REV: (A,B)->(B-A,A).
// Rejected updates retain both original states and assert fault for one cycle.
// This module does not multiply by phi or change quaternion geometry.
module golden_fib_pair #(parameter int W=32, parameter int SW=32) (
    input logic clk, rst,
    input logic [1:0] op,
    input logic signed [8*W-1:0] a_in, b_in,
    input logic signed [SW-1:0] sa_in, sb_in,
    output logic signed [8*W-1:0] a_out, b_out,
    output logic signed [SW-1:0] sa_out, sb_out,
    output logic fault
);
    localparam int EW=2*W+2;
    logic signed [8*W-1:0] next_a, next_b;
    logic signed [SW-1:0] next_sa, next_sb;
    logic bad;
    logic signed [SW:0] target_scale;
    logic signed [SW:0] da, db;
    logic signed [EW-1:0] xa, xb, xr;
    logic signed [EW-1:0] limit_lo, limit_hi;

    always_comb begin
        next_a=a_out; next_b=b_out;
        next_sa=sa_out; next_sb=sb_out;
        bad=1'b0;
        target_scale='0; da='0; db='0;
        xa='0; xb='0; xr='0;
        limit_lo= -( {{(EW-1){1'b0}},1'b1} <<< (W-1));
        limit_hi= ({{(EW-1){1'b0}},1'b1} <<< (W-1))-1;
        if (op==2'd1) begin
            next_a=a_in; next_b=b_in;
            next_sa=sa_in; next_sb=sb_in;
        end else if (op==2'd2 || op==2'd3) begin
            target_scale = ($signed(sa_out) >= $signed(sb_out)) ? $signed(sa_out) : $signed(sb_out);
            da = target_scale - $signed(sa_out);
            db = target_scale - $signed(sb_out);
            // Prevent undefined wide shifts or truncation. A later synthesis
            // optimization may replace this with a common-exponent representation.
            if (da>=W || db>=W) begin
                bad=1'b1;
            end else begin
                for (int j=0;j<8;j++) begin
                    xa=$signed({{(EW-W){a_out[j*W+W-1]}}, a_out[j*W+:W]}) <<< da;
                    xb=$signed({{(EW-W){b_out[j*W+W-1]}}, b_out[j*W+:W]}) <<< db;
                    xr=(op==2'd2) ? xa+xb : xb-xa;
                    if (xa<limit_lo || xa>limit_hi || xb<limit_lo || xb>limit_hi || xr<limit_lo || xr>limit_hi)
                        bad=1'b1;
                    if (op==2'd2) begin
                        next_a[j*W+:W]=b_out[j*W+:W];
                        next_b[j*W+:W]=xr[W-1:0];
                    end else begin
                        next_a[j*W+:W]=xr[W-1:0];
                        next_b[j*W+:W]=a_out[j*W+:W];
                    end
                end
                if (op==2'd2) begin
                    next_sa=sb_out;
                    next_sb=target_scale[SW-1:0];
                end else begin
                    next_sa=target_scale[SW-1:0];
                    next_sb=sa_out;
                end
            end
            if (bad) begin
                next_a=a_out; next_b=b_out;
                next_sa=sa_out; next_sb=sb_out;
            end
        end
    end
    always_ff @(posedge clk) begin
        if (rst) begin
            a_out<='0; b_out<='0; sa_out<='0; sb_out<='0; fault<=1'b0;
        end else begin
            a_out<=next_a; b_out<=next_b;
            sa_out<=next_sa; sb_out<=next_sb;
            fault<=bad;
        end
    end
endmodule
