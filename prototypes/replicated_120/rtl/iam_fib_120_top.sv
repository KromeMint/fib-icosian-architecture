`timescale 1ns/1ps
// 120 independent Fibonacci-pair stores over the full icosian node set.
// Each lane has registered golden-quaternion A/B and its own golden_tick.
// GLOBAL FWD/REV/TICK/COMBINED advances all 120 lanes concurrently;
// LOAD writes exactly one addressed lane. READ is an asynchronous addressed mux.
// IMPORTANT: per-lane faults reject only that lane's update. fault_any is
// aggregate reporting, NOT global rollback / a transactional commit.
module iam_fib_120_top #(
    parameter int W=32, parameter int N=120
)(
    input logic clk, rst,
    input logic [2:0] op,                 // 0 hold,1 load,2 fib,3 reverse,4 tick,5 combined
    input logic [6:0] write_node, read_node,
    input logic signed [8*W-1:0] a_in, b_in,
    input logic signed [W-1:0] sa_in, sb_in,
    output logic signed [8*W-1:0] a_read, b_read,
    output logic signed [W-1:0] sa_read, sb_read,
    output logic fault_any,
    output logic [N-1:0] fault_nodes,
    output logic read_valid
);
    logic signed [8*W-1:0] aq [0:N-1], bq [0:N-1];
    logic signed [W-1:0] ascale [0:N-1], bscale [0:N-1];
    genvar i;
    generate for (i=0;i<N;i=i+1) begin: lane
        wire [2:0] local_op = (op==3'd1 && write_node!=i) ? 3'd0 : op;
        iam_fib_chiral_top #(.W(W)) core (
            .clk(clk),.rst(rst),.op(local_op),
            .a_in(a_in),.b_in(b_in),.sa_in(sa_in),.sb_in(sb_in),
            .a_out(aq[i]),.b_out(bq[i]),
            .sa_out(ascale[i]),.sb_out(bscale[i]),.fault(fault_nodes[i])
        );
    end endgenerate
    assign fault_any = |fault_nodes;
    assign read_valid = read_node < N;
    always_comb begin
        a_read='0; b_read='0; sa_read='0; sb_read='0;
        if (read_valid) begin
            a_read=aq[read_node]; b_read=bq[read_node];
            sa_read=ascale[read_node]; sb_read=bscale[read_node];
        end
    end
endmodule
