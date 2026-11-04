`timescale 1ns/1ps
// Experimental co-resident Fibonacci + quaternion transport.
// op 0 hold, 1 load, 2 fib advance, 3 fib reverse, 4 golden tick,
// 5 combined fib advance then golden tick. The 2 operations commute
// mathematically, but only the registers and instantiated datapaths prove
// the selected circuit implementation.
module iam_fib_chiral_top #(parameter int W=32) (
    input logic clk, rst,
    input logic [2:0] op,
    input logic signed [8*W-1:0] a_in, b_in,
    input logic signed [W-1:0] sa_in, sb_in,
    output logic signed [8*W-1:0] a_out, b_out,
    output logic signed [W-1:0] sa_out, sb_out,
    output logic fault
);
    localparam int EW=2*W+2;
    logic signed [8*W-1:0] x_a, x_b;
    logic signed [W-1:0] x_sa, x_sb;
    logic signed [8*W-1:0] y_a, y_b;
    logic signed [W-1:0] y_sa, y_sb;
    logic signed [W:0] scale, da, db;
    logic signed [EW-1:0] u, v, sum;
    logic signed [EW-1:0] limit_lo, limit_hi;
    logic bad, ovf_a, ovf_b;
    always_comb begin
        x_a=a_out; x_b=b_out; x_sa=sa_out; x_sb=sb_out;
        scale='0; da='0; db='0;
        u='0; v='0; sum='0;
        limit_lo= -( {{(EW-1){1'b0}},1'b1} <<< (W-1));
        limit_hi= ({{(EW-1){1'b0}},1'b1} <<< (W-1))-1;
        bad=1'b0;
        if (op==3'd2 || op==3'd3 || op==3'd5) begin
            scale=($signed(sa_out)>=$signed(sb_out)) ? $signed(sa_out) : $signed(sb_out);
            da=scale-$signed(sa_out); db=scale-$signed(sb_out);
            if (da>=W || db>=W) bad=1'b1;
            else begin
                for (int i=0;i<8;i++) begin
                    u=$signed({{(EW-W){a_out[i*W+W-1]}}, a_out[i*W+:W]}) <<< da;
                    v=$signed({{(EW-W){b_out[i*W+W-1]}}, b_out[i*W+:W]}) <<< db;
                    sum=(op==3'd3) ? v-u : u+v;
                    if (u<limit_lo || u>limit_hi || v<limit_lo || v>limit_hi || sum<limit_lo || sum>limit_hi) bad=1'b1;
                    if (op==3'd3) begin
                        x_a[i*W+:W]=sum[W-1:0]; x_b[i*W+:W]=a_out[i*W+:W];
                    end else begin
                        x_a[i*W+:W]=b_out[i*W+:W]; x_b[i*W+:W]=sum[W-1:0];
                    end
                end
                if (op==3'd3) begin
                    x_sa=scale[W-1:0]; x_sb=sa_out;
                end else begin
                    x_sa=sb_out; x_sb=scale[W-1:0];
                end
            end
        end
    end
    // Both datapaths share the single golden tick implementation; inputs
    // are selected BEFORE the tick, avoiding a second multiplication stage.
    golden_tick #(.W(W)) ga(.q_in(x_a),.s_in(x_sa),.q_out(y_a),.s_out(y_sa),.ovf(ovf_a));
    golden_tick #(.W(W)) gb(.q_in(x_b),.s_in(x_sb),.q_out(y_b),.s_out(y_sb),.ovf(ovf_b));
    wire tick_enabled=(op==3'd4 || op==3'd5);
    wire reject=(op==3'd2 || op==3'd3 || op==3'd5) && bad ||
                (tick_enabled && (ovf_a || ovf_b));
    always_ff @(posedge clk) begin
        if (rst) begin
            a_out<='0; b_out<='0; sa_out<='0; sb_out<='0; fault<=0;
        end else begin
            fault<=reject;
            if (op==3'd1) begin
                a_out<=a_in; b_out<=b_in; sa_out<=sa_in; sb_out<=sb_in;
            end else if (!reject && (op==3'd2 || op==3'd3)) begin
                a_out<=x_a; b_out<=x_b; sa_out<=x_sa; sb_out<=x_sb;
            end else if (!reject && tick_enabled) begin
                a_out<=y_a; b_out<=y_b; sa_out<=y_sa; sb_out<=y_sb;
            end
        end
    end
endmodule
