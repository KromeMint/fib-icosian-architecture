`timescale 1ns/1ps
module tb_iam_seed_decoder120;
 logic clk=0; always #5 clk=~clk;
 logic rst=1,seed_we=0,seed_second=0,query_req=0;
 logic [1:0] seed_lane=0;
 logic signed [255:0] seed_data=0;
 logic [4:0] seed_offset=0,query_depth=0;
 logic [6:0] query_node=0,anchor_node=0;
 logic query_ready,result_valid,result_error,result_overflow;
 logic signed [255:0] result_value;
 logic signed [67:0] signed_dot_a,signed_dot_b;
 logic [6:0] node_of[0:119];
 iam_seed_decoder120 dut(.*);
 initial $readmemh("../carrier_native_120/rom/carrier_node_of.hex",node_of);
 task automatic load_seed(input bit second,input integer n);
  @(negedge clk); seed_we=1;seed_second=second;seed_lane=0;
  seed_data='0;seed_data[31:0]=n;
  @(negedge clk); seed_we=0;
 endtask
 task automatic sample(input integer pos,depth,anchor);
  @(negedge clk);if(!query_ready) $fatal(1,"decoder busy");
  query_node=node_of[pos];query_depth=depth;anchor_node=node_of[anchor];
  query_req=1;
  @(negedge clk);query_req=0;wait(result_valid);#1;
 endtask
 initial begin
  repeat(3) @(negedge clk);rst=0;
  load_seed(0,0);load_seed(1,1);
  sample(7,3,5);
  if(result_error||result_overflow||
     $signed(result_value[31:0])!==32'sd3 ||
     $signed(signed_dot_a)!==68'sd15) $fatal(1,"tree/dot mismatch");
  sample(29,1,5);
  if(!result_error) $fatal(1,"finite boundary not rejected");
  load_seed(0,1073741824);
  load_seed(1,1073741824);
  sample(7,0,0);
  if(result_error||!result_overflow) $fatal(1,"overflow not reported");
  $display("PASS: seed-only wrapper functional checks");$finish;
 end
 initial begin #20000; $fatal(1,"timeout");end
endmodule
