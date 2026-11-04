// Seed-only baseline adapter for the injection-capable RTL core.
// No duplicate recurrence datapath or independently stored 120-word image.
// Use the same read, overflow, address and signed-dot contract as the core.
module iam_seed_decoder120 #(parameter int W=32)(
 input logic clk,rst,seed_we,seed_second,
 input logic [1:0] seed_lane,
 input logic signed [8*W-1:0] seed_data,
 input logic [4:0] seed_offset,
 input logic query_req,
 output logic query_ready,
 input logic [6:0] query_node,anchor_node,
 input logic [4:0] query_depth,
 output logic result_valid,result_error,result_overflow,
 output logic signed [8*W-1:0] result_value,
 output logic signed [2*W+3:0] signed_dot_a,signed_dot_b
);
 iam_seed_decoder120_inject #(.W(W)) core(
  .clk(clk),.rst(rst),
  .seed_we(seed_we),.seed_second(seed_second),
  .seed_lane(seed_lane),.seed_data(seed_data),.seed_offset(seed_offset),
  .inject_we(1'b0),.inject_clear(1'b0),.inject_lane(2'b0),
  .inject_at(5'b0),.inject_propagate(1'b0),
  .inject_delta({(8*W){1'b0}}),
  .query_req(query_req),.query_ready(query_ready),
  .query_node(query_node),.anchor_node(anchor_node),
  .query_depth(query_depth),
  .result_valid(result_valid),.result_error(result_error),
  .result_overflow(result_overflow),
  .result_value(result_value),
  .signed_dot_a(signed_dot_a),.signed_dot_b(signed_dot_b)
 );
endmodule
