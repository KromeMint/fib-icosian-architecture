`timescale 1ns/1ps
module tb_iam_fib_carrier120_top;
    localparam int W=32;
    logic clk=0;always #5 clk=~clk;
    logic rst=1;
    logic [2:0] op=0;
    logic [1:0] lane_sel=0;
    logic [4:0] cel_sel=0;
    logic signed [8*W-1:0] value_in=0;
    logic signed [W-1:0] scale_in=0;
    logic [6:0] read_node=0;
    logic signed [8*W-1:0] read_value;
    logic signed [W-1:0] read_scale;
    logic read_valid;
    logic [3:0] overflow_fault;
    logic [5:0] length0,length1,length2,length3;
    logic [6:0] node_of [0:119];
    initial $readmemh("rom/carrier_node_of.hex",node_of);
    iam_fib_carrier120_top dut(.*);

    task automatic cycle(input logic [2:0] which);
        @(negedge clk);op=which;
        @(negedge clk);op=0;
    endtask
    task automatic seed(input int l,input int p,input int v);
        @(negedge clk);lane_sel=l[1:0];value_in='0;
        value_in[0+:W]=v;
        scale_in=l;op=(p==0)?3'd1:3'd2;
        @(negedge clk);op=0;
    endtask
    integer expected[0:3][0:29];
    integer errors=0;
    initial begin
        @(negedge clk);rst=0;
        for (int l=0;l<4;l++) begin
            seed(l,0,l+1); seed(l,1,l+2);
            expected[l][0]=l+1;expected[l][1]=l+2;
            for (int p=2;p<30;p++) expected[l][p]=expected[l][p-1]+expected[l][p-2];
        end
        for (int p=2;p<30;p++) cycle(3);
        #1;
        if (length0!=30 || length1!=30 || length2!=30 || length3!=30) errors++;
        for (int l=0;l<4;l++) for (int p=0;p<30;p++) begin
            read_node=node_of[l*30+p];#1;
            if (!read_valid || $signed(read_value[0+:W])!=expected[l][p] || read_scale!=l) errors++;
            for (int c=1;c<8;c++) if (read_value[c*W+:W]!='0) errors++;
        end
        // Edit an interior word and ensure all descendants invalidate.
        @(negedge clk);op=4;lane_sel=1;cel_sel=4;value_in='0;value_in[0+:W]=9;
        @(negedge clk);op=0;#1;
        if (length1!=5) errors++;
        read_node=node_of[1*30+5];#1;if (read_valid) errors++;
        read_node=node_of[1*30+4];#1;if (!read_valid || $signed(read_value[0+:W])!=9) errors++;
        cycle(3);
        read_node=node_of[1*30+5];#1;
        if (!read_valid || $signed(read_value[0+:W])!=expected[1][3]+9) errors++;
        // All other lanes remain full and unchanged.
        if (length0!=30 || length2!=30 || length3!=30) errors++;
        $display("carrier120 %s errors=%0d",errors==0?"PASS":"FAIL",errors);
        if (errors!=0) $fatal(1,"carrier120 failed");
        $finish;
    end
endmodule
