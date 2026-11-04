// Golden Fibonacci carrier: 4 x 30 nodes, 2 seeds + one editable delta per lane.
// Candidate RTL: no HDL simulation, synthesis, timing, or FPGA verification claimed.
module iam_seed_decoder120_inject #(parameter int W=32)(
 input logic clk,rst,seed_we,seed_second,
 input logic [1:0] seed_lane,input logic signed [8*W-1:0] seed_data,
 input logic [4:0] seed_offset,
 input logic inject_we,inject_clear,input logic [1:0] inject_lane,
 input logic [4:0] inject_at,input logic inject_propagate,
 input logic signed [8*W-1:0] inject_delta,
 input logic query_req,output logic query_ready,
 input logic [6:0] query_node,anchor_node,input logic [4:0] query_depth,
 output logic result_valid,result_error,result_overflow,
 output logic signed [8*W-1:0] result_value,
 output logic signed [2*W+3:0] signed_dot_a,signed_dot_b
);
 initial if(W!=32) $fatal(1,"W=32 is required");
 logic [6:0] linear_of_node[0:119];
 initial $readmemh("rom/node_to_linear.hex",linear_of_node);
 logic signed [8*W-1:0] seed[0:3][0:1],edelta[0:3];
 logic [4:0] offset[0:3],eindex[0:3];
 logic [1:0] loaded[0:3];
 logic eval[0:3],eprop[0:3];
 function automatic logic signed [63:0] fib_value(input logic signed [7:0] n);
   case(n)
-8'sd30: fib_value=-64'sd832040;
-8'sd29: fib_value=64'sd514229;
-8'sd28: fib_value=-64'sd317811;
-8'sd27: fib_value=64'sd196418;
-8'sd26: fib_value=-64'sd121393;
-8'sd25: fib_value=64'sd75025;
-8'sd24: fib_value=-64'sd46368;
-8'sd23: fib_value=64'sd28657;
-8'sd22: fib_value=-64'sd17711;
-8'sd21: fib_value=64'sd10946;
-8'sd20: fib_value=-64'sd6765;
-8'sd19: fib_value=64'sd4181;
-8'sd18: fib_value=-64'sd2584;
-8'sd17: fib_value=64'sd1597;
-8'sd16: fib_value=-64'sd987;
-8'sd15: fib_value=64'sd610;
-8'sd14: fib_value=-64'sd377;
-8'sd13: fib_value=64'sd233;
-8'sd12: fib_value=-64'sd144;
-8'sd11: fib_value=64'sd89;
-8'sd10: fib_value=-64'sd55;
-8'sd9: fib_value=64'sd34;
-8'sd8: fib_value=-64'sd21;
-8'sd7: fib_value=64'sd13;
-8'sd6: fib_value=-64'sd8;
-8'sd5: fib_value=64'sd5;
-8'sd4: fib_value=-64'sd3;
-8'sd3: fib_value=64'sd2;
-8'sd2: fib_value=-64'sd1;
-8'sd1: fib_value=64'sd1;
8'sd0: fib_value=64'sd0;
8'sd1: fib_value=64'sd1;
8'sd2: fib_value=64'sd1;
8'sd3: fib_value=64'sd2;
8'sd4: fib_value=64'sd3;
8'sd5: fib_value=64'sd5;
8'sd6: fib_value=64'sd8;
8'sd7: fib_value=64'sd13;
8'sd8: fib_value=64'sd21;
8'sd9: fib_value=64'sd34;
8'sd10: fib_value=64'sd55;
8'sd11: fib_value=64'sd89;
8'sd12: fib_value=64'sd144;
8'sd13: fib_value=64'sd233;
8'sd14: fib_value=64'sd377;
8'sd15: fib_value=64'sd610;
8'sd16: fib_value=64'sd987;
8'sd17: fib_value=64'sd1597;
8'sd18: fib_value=64'sd2584;
8'sd19: fib_value=64'sd4181;
8'sd20: fib_value=64'sd6765;
8'sd21: fib_value=64'sd10946;
8'sd22: fib_value=64'sd17711;
8'sd23: fib_value=64'sd28657;
8'sd24: fib_value=64'sd46368;
8'sd25: fib_value=64'sd75025;
8'sd26: fib_value=64'sd121393;
8'sd27: fib_value=64'sd196418;
8'sd28: fib_value=64'sd317811;
8'sd29: fib_value=64'sd514229;
8'sd30: fib_value=64'sd832040;
8'sd31: fib_value=64'sd1346269;
8'sd32: fib_value=64'sd2178309;
8'sd33: fib_value=64'sd3524578;
8'sd34: fib_value=64'sd5702887;
8'sd35: fib_value=64'sd9227465;
8'sd36: fib_value=64'sd14930352;
8'sd37: fib_value=64'sd24157817;
8'sd38: fib_value=64'sd39088169;
8'sd39: fib_value=64'sd63245986;
8'sd40: fib_value=64'sd102334155;
8'sd41: fib_value=64'sd165580141;
8'sd42: fib_value=64'sd267914296;
8'sd43: fib_value=64'sd433494437;
8'sd44: fib_value=64'sd701408733;
8'sd45: fib_value=64'sd1134903170;
8'sd46: fib_value=64'sd1836311903;
8'sd47: fib_value=64'sd2971215073;
8'sd48: fib_value=64'sd4807526976;
8'sd49: fib_value=64'sd7778742049;
8'sd50: fib_value=64'sd12586269025;
8'sd51: fib_value=64'sd20365011074;
8'sd52: fib_value=64'sd32951280099;
8'sd53: fib_value=64'sd53316291173;
8'sd54: fib_value=64'sd86267571272;
8'sd55: fib_value=64'sd139583862445;
8'sd56: fib_value=64'sd225851433717;
8'sd57: fib_value=64'sd365435296162;
8'sd58: fib_value=64'sd591286729879;
8'sd59: fib_value=64'sd956722026041;
8'sd60: fib_value=64'sd1548008755920;
8'sd61: fib_value=64'sd2504730781961;
     default: fib_value=64'sd0;
   endcase
 endfunction
 function automatic logic signed [63:0] choose(input integer k,t);
   logic signed [63:0] v;v=1;
   if(t<0||t>k) v=0;
   else for(integer z=1;z<=t;z=z+1) v=(v*(k-z+1))/z;
   return v;
 endfunction
 function automatic logic signed [63:0] correction(input integer lane,pos,depth);
   integer idx;logic signed [63:0] total,x;
   idx=0;total=0;x=0;
   if(eval[lane]) begin
     for(integer t=0;t<30;t=t+1) if(t<=depth) begin
       idx=pos+t;x=0;
       if(eprop[lane]) begin
         if(idx>=eindex[lane]) x=fib_value($signed(idx-eindex[lane]+1));
       end else if(idx==eindex[lane]) x=1;
       if(((depth-t)&1)!=0) x=-x;
       total=total+choose(depth,t)*x;
     end
   end
   return total;
 endfunction
 typedef enum logic[1:0]{IDLE,DECODE,DOT} state_t;
 state_t state;
 logic [6:0] node_r,anchor_r;
 logic [4:0] depth_r;
 logic signed [8*W-1:0] target_c,anchor_c,target_reg,anchor_reg;
 logic bad_c,ovf_c,bad_r,ovf_r;
 logic signed [127:0] dot_a_c,dot_b_c;
 always_comb begin : reconstruct
   integer lin_t,lin_a,lt,la,pt,pa,nt,na;
   logic signed [63:0] f0t,f1t,f0a,f1a,ct,ca;
   logic signed [127:0] vt,va;
   target_c='0;anchor_c='0;bad_c=1;ovf_c=0;
   lin_t=0;lin_a=0;lt=0;la=0;pt=0;pa=0;nt=0;na=0;
   f0t=0;f1t=0;f0a=0;f1a=0;ct=0;ca=0;vt=0;va=0;
   if(node_r<120 && anchor_r<120) begin
     lin_t=linear_of_node[node_r];lin_a=linear_of_node[anchor_r];
     lt=lin_t/30;pt=lin_t%30;la=lin_a/30;pa=lin_a%30;
     if((pt+depth_r)<30 && loaded[lt]==2'b11 && loaded[la]==2'b11) begin
       bad_c=0;nt=offset[lt]+pt-depth_r;na=offset[la]+pa;
       f0t=fib_value($signed(nt-1));f1t=fib_value($signed(nt));
       f0a=fib_value($signed(na-1));f1a=fib_value($signed(na));
       ct=correction(lt,pt,depth_r);ca=correction(la,pa,0);
       for(integer k=0;k<8;k=k+1) begin
         vt=$signed(seed[lt][0][k*W+:W])*f0t +
            $signed(seed[lt][1][k*W+:W])*f1t +
            $signed(edelta[lt][k*W+:W])*ct;
         va=$signed(seed[la][0][k*W+:W])*f0a +
            $signed(seed[la][1][k*W+:W])*f1a +
            $signed(edelta[la][k*W+:W])*ca;
         target_c[k*W+:W]=vt[W-1:0];anchor_c[k*W+:W]=va[W-1:0];
         if(vt!=$signed({{(128-W){vt[W-1]}},vt[W-1:0]}) ||
            va!=$signed({{(128-W){va[W-1]}},va[W-1:0]})) ovf_c=1;
       end
     end
   end
 end
 always_comb begin : dot_product
   logic signed [127:0] a,b,c,d;
   a=0;b=0;c=0;d=0;dot_a_c=0;dot_b_c=0;
   for(integer k=0;k<4;k=k+1) begin
     a=$signed(anchor_reg[(2*k)*W+:W]);
     b=$signed(anchor_reg[(2*k+1)*W+:W]);
     c=$signed(target_reg[(2*k)*W+:W]);
     d=$signed(target_reg[(2*k+1)*W+:W]);
     dot_a_c=dot_a_c+a*c+b*d;
     dot_b_c=dot_b_c+a*d+b*c+b*d;
   end
 end
 assign query_ready=(state==IDLE);
 always_ff @(posedge clk) begin
   if(rst) begin
     for(integer i=0;i<4;i++) begin
       seed[i][0]<='0;seed[i][1]<='0;
       edelta[i]<='0;offset[i]<=0;eindex[i]<=0;
       loaded[i]<=0;eval[i]<=0;eprop[i]<=0;
     end
     state<=IDLE;node_r<=0;anchor_r<=0;depth_r<=0;
     target_reg<='0;anchor_reg<='0;bad_r<=0;ovf_r<=0;
     result_valid<=0;result_error<=0;result_overflow<=0;
     result_value<='0;signed_dot_a<='0;signed_dot_b<='0;
   end else begin
     result_valid<=0;
     if(state==IDLE) begin
       if(seed_we) begin
         seed[seed_lane][seed_second]<=seed_data;
         loaded[seed_lane][seed_second]<=1;
         if(!seed_second) begin
           loaded[seed_lane][1]<=0;offset[seed_lane]<=seed_offset;eval[seed_lane]<=0;
         end
       end else if(inject_clear) eval[inject_lane]<=0;
       else if(inject_we && inject_at<30) begin
         edelta[inject_lane]<=inject_delta;eindex[inject_lane]<=inject_at;
         eprop[inject_lane]<=inject_propagate;eval[inject_lane]<=1;
       end
     end
     case(state)
       IDLE: if(query_req && !seed_we && !inject_we && !inject_clear) begin
         node_r<=query_node;anchor_r<=anchor_node;depth_r<=query_depth;
         state<=DECODE;
       end
       DECODE: begin
         target_reg<=target_c;anchor_reg<=anchor_c;
         bad_r<=bad_c;ovf_r<=ovf_c;state<=DOT;
       end
       DOT: begin
         result_valid<=1;result_error<=bad_r;result_overflow<=ovf_r;
         if(!bad_r&&!ovf_r) begin
           result_value<=target_reg;
           signed_dot_a<=dot_a_c[2*W+3:0];
           signed_dot_b<=dot_b_c[2*W+3:0];
         end else begin
           result_value<='0;signed_dot_a<='0;signed_dot_b<='0;
         end
         state<=IDLE;
       end
       default:state<=IDLE;
     endcase
   end
 end
endmodule
