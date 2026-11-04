`timescale 1ns/1ps
module tb_iam_fib_120_top;
    localparam int W=32,N=120;
    logic clk=0; always #5 clk=~clk;
    logic rst=1;
    logic [2:0] op=0;
    logic [6:0] write_node=0,read_node=0;
    logic signed [8*W-1:0] a_in='0,b_in='0;
    logic signed [W-1:0] sa_in=0,sb_in=0;
    wire signed [8*W-1:0] a_read,b_read;
    wire signed [W-1:0] sa_read,sb_read;
    wire fault_any, read_valid;
    wire [N-1:0] fault_nodes;
    iam_fib_120_top #(.W(W),.N(N)) dut(.*);

    task automatic cycle(input logic [2:0] cmd);
        @(negedge clk); op=cmd;
        @(posedge clk); #1;
        if (fault_any) $fatal(1,"fault during op=%0d; nodes=%h",cmd,fault_nodes);
    endtask
    function automatic bit eq_scaled(input logic signed [W-1:0] numer,
                                     input logic signed [W-1:0] scale,
                                     input integer expected);
        longint signed lhs,rhs;
        if(scale>20 || scale< -20) return 0;
        lhs=numer; rhs=expected;
        if(scale>=0) rhs=rhs <<< scale;
        else lhs=lhs <<< -scale;
        return lhs===rhs;
    endfunction
    task automatic check(input int node_id,input int aval,input int bval);
        read_node=node_id[6:0]; #1;
        if (!read_valid || !eq_scaled($signed(a_read[0+:W]),sa_read,aval)
            || !eq_scaled($signed(b_read[0+:W]),sb_read,bval))
            $fatal(1,"node=%0d A=%0d/%0d B=%0d/%0d expected=%0d,%0d",
                   node_id,$signed(a_read[0+:W]),sa_read,
                   $signed(b_read[0+:W]),sb_read,aval,bval);
        for(int c=1;c<8;c++) begin
            // All test seeds are real-only; for pure real inputs, 30-tick recall
            // must restore the imaginary coordinates to zero as well.
            if($signed(a_read[c*W+:W])!==0 || $signed(b_read[c*W+:W])!==0)
                $fatal(1,"node=%0d coord=%0d unexpected imaginary coefficient",node_id,c);
        end
    endtask
    initial begin
        repeat(2) @(negedge clk); rst=0;
        // Independently seed every single node; distinct A and B values.
        for(int k=0;k<N;k++) begin
            @(negedge clk); op=1; write_node=k[6:0];
            a_in='0;b_in='0;sa_in=0;sb_in=0;
            a_in[0+:W]=k+1; b_in[0+:W]=2*k+3;
        end
        cycle(0);
        for(int k=0;k<N;k++) check(k,k+1,2*k+3);
        // Fibonacci forward changes every lane; reverse restores every lane.
        cycle(2);
        for(int k=0;k<N;k++) check(k,2*k+3,3*k+4);
        cycle(3);
        for(int k=0;k<N;k++) check(k,k+1,2*k+3);
        // 30 independent geometric arithmetic evolutions; store persists.
        for(int t=0;t<30;t++) cycle(4);
        for(int k=0;k<N;k++) check(k,k+1,2*k+3);
        // One combined transition plus 29 ticks => Fibonacci result at every node.
        cycle(5);
        for(int t=0;t<29;t++) cycle(4);
        for(int k=0;k<N;k++) check(k,2*k+3,3*k+4);
        // Independent overwrite: no other node changes.
        @(negedge clk); op=1;write_node=57;a_in='0;b_in='0;
        a_in[0+:W]=777;b_in[0+:W]=-123;
        cycle(0);
        for(int k=0;k<N;k++) if(k==57) check(k,777,-123);
           else check(k,2*k+3,3*k+4);
        // Invalid node address should never return a physical state.
        read_node=7'd127; #1;
        if(read_valid!==0) $fatal(1,"invalid address accepted");
        $display("PASS: 120-node independent LOAD/READ, global FWD/REV, 30-tick recall, combined evolve, isolated rewrite");
        $finish;
    end
endmodule
