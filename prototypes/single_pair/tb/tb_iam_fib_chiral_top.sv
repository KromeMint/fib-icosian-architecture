`timescale 1ns/1ps
module tb_iam_fib_chiral_top;
    localparam int W=32;
    logic clk=0; always #5 clk=~clk;
    logic rst=1;
    logic [2:0] op=0;
    logic signed [8*W-1:0] a_in='0,b_in='0;
    logic signed [W-1:0] sa_in=0,sb_in=0;
    wire signed [8*W-1:0] a_out,b_out;
    wire signed [W-1:0] sa_out,sb_out;
    wire fault;
    iam_fib_chiral_top #(.W(W)) dut(.*);
    task automatic commit(input logic [2:0] mode);
      @(negedge clk); op=mode;
      @(posedge clk); #1;
      if (fault) $fatal(1,"unexpected fault op=%d",mode);
    endtask
    // Compare represented rational values, not raw numerators: C normalizes
    // the dyadic denominator independently at each tick.
    function automatic bit equals_int(input logic signed [W-1:0] num,
                                      input logic signed [W-1:0] scale,
                                      input integer expected);
      longint signed lhs,rhs;
      if (scale>30 || scale< -30) return 0;
      lhs=num; rhs=expected;
      if (scale>=0) rhs=rhs <<< scale;
      else lhs=lhs <<< (-scale);
      return lhs==rhs;
    endfunction
    task automatic check_real(input integer aa,input integer bb);
      if (!equals_int(a_out[0+:W],sa_out,aa) ||
          !equals_int(b_out[0+:W],sb_out,bb))
        $fatal(1,"real value mismatch A_num=%d A_s=%d B_num=%d B_s=%d expected=%d,%d",
          $signed(a_out[0+:W]),sa_out,$signed(b_out[0+:W]),sb_out,aa,bb);
    endtask
    initial begin
      repeat(2) @(negedge clk); rst=0;
      // A=1, B=2 (real component only), Fibonacci -> (2,3).
      a_in[0+:W]=1; b_in[0+:W]=2;
      commit(1); check_real(1,2);
      commit(2); check_real(2,3);
      commit(3); check_real(1,2);
      // Combined operator: F followed by C. 30 C ticks -> F(A,B),
      // proving the transformed pair can be held and returned.
      commit(5);
      for(int i=0;i<29;i++) commit(4);
      check_real(2,3);
      // 15 additional C gives antipodes, 15 more restores value.
      for(int i=0;i<15;i++) commit(4);
      check_real(-2,-3);
      for(int i=0;i<15;i++) commit(4);
      check_real(2,3);
      // Same-scale overflow must be detected and state retained.
      a_in='0; b_in='0; a_in[0+:W]=32'sh7fffffff; b_in[0+:W]=1;
      commit(1);
      @(negedge clk); op=2;
      @(posedge clk); #1;
      if (!fault || $signed(a_out[0+:W])!==32'sh7fffffff ||
          $signed(b_out[0+:W])!==1) $fatal(1,"overflow retention failed");
      // Unequal scales: 1/2 + 1 = 3/2, forward pair is (1,3/2).
      a_in='0; b_in='0; a_in[0+:W]=1; b_in[0+:W]=1;
      sa_in=1; sb_in=0;
      commit(1); commit(2);
      if ($signed(a_out[0+:W])!==1 || sa_out!==0 ||
          $signed(b_out[0+:W])!==3 || sb_out!==1)
        $fatal(1,"scale alignment failed");
      $display("PASS: Fibonacci/reverse/combined C^30/fold/overflow/scale alignment");
      $finish;
    end
endmodule
