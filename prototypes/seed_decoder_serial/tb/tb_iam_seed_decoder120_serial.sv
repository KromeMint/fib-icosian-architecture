`timescale 1ns/1ps
// Directed serial-engine testbench. NOT YET EXECUTED in an HDL simulator.
module tb_iam_seed_decoder120_serial;
 logic clk=0;always #5 clk=~clk;
 logic rst=1,seed_we=0,seed_second=0,query_req=0;
 logic [1:0] seed_lane=0;
 logic signed [255:0] seed_data=0;
 logic [4:0] seed_offset=0,query_depth=0;
 logic [6:0] query_node=0,anchor_node=0;
 logic inject_we=0,inject_clear=0,inject_propagate=0;
 logic [1:0] inject_lane=0;logic [4:0] inject_at=0;
 logic signed [255:0] inject_delta=0;
 logic query_ready,result_valid,result_error,result_overflow;
 logic signed [255:0] result_value;
 logic signed [67:0] signed_dot_a,signed_dot_b;
 logic [6:0] node_of[0:119];integer cycles;
 iam_seed_decoder120_serial dut(.*);
 initial $readmemh("../carrier_native_120/rom/carrier_node_of.hex",node_of);
 task automatic seed(input bit second,input integer x);
   @(negedge clk);seed_we=1;seed_second=second;seed_lane=0;seed_offset=0;
   seed_data='0;seed_data[31:0]=x;
   @(negedge clk);seed_we=0;
 endtask
 task automatic edit(input bit prop,input integer at,input integer delta);
   @(negedge clk);inject_we=1;inject_lane=0;inject_at=at;
   inject_propagate=prop;inject_delta='0;inject_delta[31:0]=delta;
   @(negedge clk);inject_we=0;
 endtask
 task automatic clear_edit;
   @(negedge clk);inject_clear=1;inject_lane=0;
   @(negedge clk);inject_clear=0;
 endtask
 task automatic query(input integer pos,depth,anchor);
   @(negedge clk);if(!query_ready)$fatal(1,"busy");
   query_node=node_of[pos];query_depth=depth;anchor_node=node_of[anchor];
   query_req=1;cycles=0;
   @(negedge clk);query_req=0;
   do begin @(posedge clk);cycles=cycles+1;end while(!result_valid);
   #1;
 endtask
 initial begin
   repeat(3)@(negedge clk);rst=0;
   seed(0,0);seed(1,1);query(7,3,5);
   if(result_error||result_overflow||
      $signed(result_value[31:0])!==32'sd3||
      $signed(signed_dot_a)!==68'sd15)$fatal(1,"baseline");
   edit(0,7,2);query(7,0,5);
   if($signed(result_value[31:0])!==32'sd15||
      $signed(signed_dot_a)!==68'sd75)$fatal(1,"point");
   query(6,2,5);
   if($signed(result_value[31:0])!==-32'sd1)$fatal(1,"point difference");
   clear_edit();edit(1,7,2);query(9,0,5);
   if($signed(result_value[31:0])!==32'sd38)$fatal(1,"propagated");
   query(6,2,5);
   if($signed(result_value[31:0])!==32'sd1)$fatal(1,"prop diff");
   clear_edit();query(0,29,0);
   if(result_error||result_overflow||
      $signed(result_value[31:0])!==32'sd514229)$fatal(1,"depth29");
   if(cycles<490)$fatal(1,"not serial");
   query(29,1,0);if(!result_error)$fatal(1,"boundary");
   seed(0,1073741824);seed(1,1073741824);query(7,0,0);
   if(result_error||!result_overflow)$fatal(1,"overflow");
   $display("PASS serial injected Fibonacci");$finish;
 end
 initial begin #100000;$fatal(1,"timeout");end
endmodule
