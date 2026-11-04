// Serial injection-correction golden Fibonacci engine; candidate RTL, not HDL-simulated.
// 4 lanes x 30 canonical icosian carrier slots. One edit record per lane.
// Point and causally propagating edits; finite/open tree differences, not cycle wrap.
module iam_seed_decoder120_serial #(parameter int W=32)(
 input logic clk,rst,seed_we,seed_second,
 input logic [1:0] seed_lane,
 input logic signed [8*W-1:0] seed_data,
 input logic [4:0] seed_offset,
 input logic inject_we,inject_clear,
 input logic [1:0] inject_lane,
 input logic [4:0] inject_at,
 input logic inject_propagate,
 input logic signed [8*W-1:0] inject_delta,
 input logic query_req,output logic query_ready,
 input logic [6:0] query_node,anchor_node,
 input logic [4:0] query_depth,
 output logic result_valid,result_error,result_overflow,
 output logic signed [8*W-1:0] result_value,
 output logic signed [2*W+3:0] signed_dot_a,signed_dot_b
);
 initial if(W!=32)$fatal(1,"W=32 only");
 logic [6:0] linear_of_node[0:119];
 initial $readmemh("rom/node_to_linear.hex",linear_of_node);
 logic signed [8*W-1:0] seed[0:3][0:1],edelta[0:3];
 logic [4:0] offsets[0:3],eindex[0:3];
 logic [1:0] loaded[0:3];
 logic eval[0:3],eprop[0:3];
 function automatic logic signed [63:0] fib_value(input logic signed [7:0] n);
   case(n)
-8'sd30:fib_value=-64'sd832040;
-8'sd29:fib_value=64'sd514229;
-8'sd28:fib_value=-64'sd317811;
-8'sd27:fib_value=64'sd196418;
-8'sd26:fib_value=-64'sd121393;
-8'sd25:fib_value=64'sd75025;
-8'sd24:fib_value=-64'sd46368;
-8'sd23:fib_value=64'sd28657;
-8'sd22:fib_value=-64'sd17711;
-8'sd21:fib_value=64'sd10946;
-8'sd20:fib_value=-64'sd6765;
-8'sd19:fib_value=64'sd4181;
-8'sd18:fib_value=-64'sd2584;
-8'sd17:fib_value=64'sd1597;
-8'sd16:fib_value=-64'sd987;
-8'sd15:fib_value=64'sd610;
-8'sd14:fib_value=-64'sd377;
-8'sd13:fib_value=64'sd233;
-8'sd12:fib_value=-64'sd144;
-8'sd11:fib_value=64'sd89;
-8'sd10:fib_value=-64'sd55;
-8'sd9:fib_value=64'sd34;
-8'sd8:fib_value=-64'sd21;
-8'sd7:fib_value=64'sd13;
-8'sd6:fib_value=-64'sd8;
-8'sd5:fib_value=64'sd5;
-8'sd4:fib_value=-64'sd3;
-8'sd3:fib_value=64'sd2;
-8'sd2:fib_value=-64'sd1;
-8'sd1:fib_value=64'sd1;
8'sd0:fib_value=64'sd0;
8'sd1:fib_value=64'sd1;
8'sd2:fib_value=64'sd1;
8'sd3:fib_value=64'sd2;
8'sd4:fib_value=64'sd3;
8'sd5:fib_value=64'sd5;
8'sd6:fib_value=64'sd8;
8'sd7:fib_value=64'sd13;
8'sd8:fib_value=64'sd21;
8'sd9:fib_value=64'sd34;
8'sd10:fib_value=64'sd55;
8'sd11:fib_value=64'sd89;
8'sd12:fib_value=64'sd144;
8'sd13:fib_value=64'sd233;
8'sd14:fib_value=64'sd377;
8'sd15:fib_value=64'sd610;
8'sd16:fib_value=64'sd987;
8'sd17:fib_value=64'sd1597;
8'sd18:fib_value=64'sd2584;
8'sd19:fib_value=64'sd4181;
8'sd20:fib_value=64'sd6765;
8'sd21:fib_value=64'sd10946;
8'sd22:fib_value=64'sd17711;
8'sd23:fib_value=64'sd28657;
8'sd24:fib_value=64'sd46368;
8'sd25:fib_value=64'sd75025;
8'sd26:fib_value=64'sd121393;
8'sd27:fib_value=64'sd196418;
8'sd28:fib_value=64'sd317811;
8'sd29:fib_value=64'sd514229;
8'sd30:fib_value=64'sd832040;
8'sd31:fib_value=64'sd1346269;
8'sd32:fib_value=64'sd2178309;
8'sd33:fib_value=64'sd3524578;
8'sd34:fib_value=64'sd5702887;
8'sd35:fib_value=64'sd9227465;
8'sd36:fib_value=64'sd14930352;
8'sd37:fib_value=64'sd24157817;
8'sd38:fib_value=64'sd39088169;
8'sd39:fib_value=64'sd63245986;
8'sd40:fib_value=64'sd102334155;
8'sd41:fib_value=64'sd165580141;
8'sd42:fib_value=64'sd267914296;
8'sd43:fib_value=64'sd433494437;
8'sd44:fib_value=64'sd701408733;
8'sd45:fib_value=64'sd1134903170;
8'sd46:fib_value=64'sd1836311903;
8'sd47:fib_value=64'sd2971215073;
8'sd48:fib_value=64'sd4807526976;
8'sd49:fib_value=64'sd7778742049;
8'sd50:fib_value=64'sd12586269025;
8'sd51:fib_value=64'sd20365011074;
8'sd52:fib_value=64'sd32951280099;
8'sd53:fib_value=64'sd53316291173;
8'sd54:fib_value=64'sd86267571272;
8'sd55:fib_value=64'sd139583862445;
8'sd56:fib_value=64'sd225851433717;
8'sd57:fib_value=64'sd365435296162;
8'sd58:fib_value=64'sd591286729879;
8'sd59:fib_value=64'sd956722026041;
8'sd60:fib_value=64'sd1548008755920;
   default:fib_value=0;
   endcase
 endfunction
 typedef enum logic[2:0]{IDLE,SELECT,SAMPLE,DIFF,FINISH,DOT,RESP} state_t;
 state_t state;
 logic [6:0] nr,ar,chosen,linear;
 logic [4:0] dr,chosen_depth,mpos,pos,depth,sample,order;
 logic [1:0] mlane,lane;
 logic good,is_anchor;
 logic signed [63:0] diffs[0:29],work,correction,h;
 logic signed [7:0] hidx;
 logic signed [8*W-1:0] word,tw,aw;
 logic word_overflow;
 logic signed [127:0] wide,dota,dotb;
 always_comb begin
   chosen=is_anchor?ar:nr;chosen_depth=is_anchor?0:dr;
   linear=0;mlane=0;mpos=0;good=0;
   if(chosen<120) begin
     linear=linear_of_node[chosen];mlane=linear/30;mpos=linear%30;
     good=(linear<120 && mpos+chosen_depth<30 && loaded[mlane]==2'b11);
   end
 end
 always_comb begin
   h=0;hidx=0;
   if(eval[lane] && pos+sample>=eindex[lane]) begin
     if(eprop[lane]) begin
       hidx=$signed({1'b0,pos})+$signed({1'b0,sample})
            -$signed({1'b0,eindex[lane]})+8'sd1;
       h=fib_value(hidx);
     end else if(pos+sample==eindex[lane])h=64'sd1;
   end
 end
 always_comb begin : reconstruct
   logic signed [7:0] n;
   logic signed [63:0] f0,f1;
   n=$signed({1'b0,offsets[lane]})+$signed({1'b0,pos})
     -$signed({1'b0,depth});
   f0=fib_value(n-8'sd1);f1=fib_value(n);
   wide=0;word='0;word_overflow=0;
   for(int c=0;c<8;c++) begin
     wide=$signed(seed[lane][0][c*W+:W])*f0
          +$signed(seed[lane][1][c*W+:W])*f1
          +$signed(edelta[lane][c*W+:W])*correction;
     word[c*W+:W]=wide[W-1:0];
     if(wide!=$signed({{(128-W){wide[W-1]}},wide[W-1:0]}))
       word_overflow=1;
   end
 end
 always_comb begin : dotproduct
   logic signed [127:0] a,b,c,d;
   dota=0;dotb=0;a=0;b=0;c=0;d=0;
   for(int k=0;k<4;k++) begin
     a=$signed(aw[2*k*W+:W]);b=$signed(aw[(2*k+1)*W+:W]);
     c=$signed(tw[2*k*W+:W]);d=$signed(tw[(2*k+1)*W+:W]);
     dota=dota+a*c+b*d;
     dotb=dotb+a*d+b*c+b*d;
   end
 end
 assign query_ready=(state==IDLE);
 always_ff @(posedge clk) begin
   if(rst) begin
     for(int l=0;l<4;l++) begin
       seed[l][0]<='0;seed[l][1]<='0;
       edelta[l]<='0;offsets[l]<=0;eindex[l]<=0;
       loaded[l]<=0;eval[l]<=0;eprop[l]<=0;
     end
     for(int k=0;k<30;k++)diffs[k]<=0;
     nr<=0;ar<=0;dr<=0;is_anchor<=0;
     lane<=0;pos<=0;depth<=0;sample<=0;order<=0;work<=0;correction<=0;
     tw<='0;aw<='0;result_value<='0;signed_dot_a<=0;signed_dot_b<=0;
     result_valid<=0;result_error<=0;result_overflow<=0;state<=IDLE;
   end else begin
     result_valid<=0;
     if(state==IDLE) begin
       if(seed_we) begin
         seed[seed_lane][seed_second]<=seed_data;
         loaded[seed_lane][seed_second]<=1;
         if(!seed_second) begin
           loaded[seed_lane][1]<=0;offsets[seed_lane]<=seed_offset;
           eval[seed_lane]<=0;
         end
       end else if(inject_clear)eval[inject_lane]<=0;
       else if(inject_we && inject_at<30) begin
         eval[inject_lane]<=1;eindex[inject_lane]<=inject_at;
         eprop[inject_lane]<=inject_propagate;edelta[inject_lane]<=inject_delta;
       end
     end
     case(state)
       IDLE:if(query_req&&!seed_we&&!inject_we&&!inject_clear) begin
         nr<=query_node;ar<=anchor_node;dr<=query_depth;is_anchor<=0;
         result_error<=0;result_overflow<=0;state<=SELECT;
       end
       SELECT:if(!good) begin result_error<=1;state<=RESP;end
         else begin
           lane<=mlane;pos<=mpos;depth<=chosen_depth;sample<=0;
           state<=SAMPLE;
         end
       SAMPLE:begin work<=h;order<=0;state<=DIFF;end
       DIFF:begin
         // One scalar difference update per clock; NO combinational binomial sum.
         diffs[order]<=work;
         if(order<sample) begin
           work<=work-diffs[order];order<=order+1'b1;
         end else if(sample<depth) begin
           sample<=sample+1'b1;state<=SAMPLE;
         end else begin correction<=work;state<=FINISH;end
       end
       FINISH:if(word_overflow)begin result_overflow<=1;state<=RESP;end
         else if(!is_anchor) begin tw<=word;is_anchor<=1;state<=SELECT;end
         else begin aw<=word;state<=DOT;end
       DOT:begin
         result_value<=tw;
         signed_dot_a<=dota[2*W+3:0];signed_dot_b<=dotb[2*W+3:0];
         state<=RESP;
       end
       RESP:begin
         result_valid<=1;
         if(result_error||result_overflow)begin
           result_value<='0;signed_dot_a<='0;signed_dot_b<='0;
         end
         state<=IDLE;
       end
       default:state<=IDLE;
     endcase
   end
 end
endmodule
