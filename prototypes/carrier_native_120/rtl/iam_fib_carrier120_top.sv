`timescale 1ns/1ps
// Carrier-native spatial Fibonacci generator. Four 30-node circuits are routed
// using the repository's canonical C(q)=g5*q*g6 TICK permutation order.
// Each node stores ONE 8-coefficient golden quaternion at a PER-LANE shared
// dyadic exponent. It does NOT instantiate golden_tick for arbitrary payloads.
// The geometry supplies positional E; the recurrence is E^2-E-I=0 on valid
// windows. An injected existing word invalidates its successor suffix so it
// can be regenerated consistently; no cyclic wrap is ever treated as Fibonacci.
// No physical metric implied; synthesizable baseline, awaiting HDL simulation.
module iam_fib_carrier120_top #(
    parameter int W=32
)(
    input  logic clk, rst,
    input  logic [2:0] op, // 0 HOLD 1 SEED0 2 SEED1 3 GENERATE(all) 4 INJECT
    input  logic [1:0] lane_sel,
    input  logic [4:0] cel_sel,
    input  logic signed [8*W-1:0] value_in,
    input  logic signed [W-1:0] scale_in,  // sampled on SEED0
    input  logic [6:0] read_node,
    output logic signed [8*W-1:0] read_value,
    output logic signed [W-1:0] read_scale,
    output logic read_valid,
    output logic [3:0] overflow_fault,
    output logic [5:0] length0, length1, length2, length3
);
    logic [6:0] node_of [0:119];
    initial $readmemh("rom/carrier_node_of.hex",node_of);

    logic signed [8*W-1:0] word [0:119];
    logic valid [0:119];
    logic [5:0] used [0:3];
    logic signed [W-1:0] exponent [0:3];

    logic [3:0] step_ok, step_overflow;
    logic signed [8*W-1:0] step_value [0:3];
    always_comb begin
        step_ok='0;
        step_overflow='0;
        for (int l=0;l<4;l++) begin
            step_value[l]='0;
            if (used[l]>=2 && used[l]<30) begin
                logic [6:0] addr0,addr1;
                addr0=node_of[l*30+used[l]-2];
                addr1=node_of[l*30+used[l]-1];
                if (valid[addr0] && valid[addr1]) begin
                    step_ok[l]=1'b1;
                    for (int c=0;c<8;c++) begin
                        logic signed [W:0] z;
                        z=$signed({word[addr0][c*W+W-1],word[addr0][c*W+:W]})
                         +$signed({word[addr1][c*W+W-1],word[addr1][c*W+:W]});
                        if (z[W]!=z[W-1]) step_overflow[l]=1'b1;
                        step_value[l][c*W+:W]=z[W-1:0];
                    end
                end
            end
        end
    end
    always_ff @(posedge clk) begin
        if (rst) begin
            for (int i=0;i<120;i++) begin word[i]<='0;valid[i]<=1'b0;end
            for (int l=0;l<4;l++) begin used[l]<=0; exponent[l]<=0;end
            overflow_fault<='0;
        end else begin
            overflow_fault<='0;
            case (op)
                3'd1: begin // SEED0 starts/restarts a lane; retain other lanes
                    for (int p=0;p<30;p++) valid[node_of[lane_sel*30+p]]<=1'b0;
                    word[node_of[lane_sel*30]]<=value_in;
                    valid[node_of[lane_sel*30]]<=1'b1;
                    exponent[lane_sel]<=scale_in;
                    used[lane_sel]<=1;
                end
                3'd2: if (used[lane_sel]==1) begin // SEED1
                    word[node_of[lane_sel*30+1]]<=value_in;
                    valid[node_of[lane_sel*30+1]]<=1'b1;
                    used[lane_sel]<=2;
                end
                3'd3: begin // one spatial Fibonacci advance per active lane
                    for (int l=0;l<4;l++) begin
                        if (step_overflow[l]) overflow_fault[l]<=1'b1;
                        else if (step_ok[l]) begin
                            word[node_of[l*30+used[l]]]<=step_value[l];
                            valid[node_of[l*30+used[l]]]<=1'b1;
                            used[l]<=used[l]+1'b1;
                        end
                    end
                end
                3'd4: begin // inject at any already-valid node; invalidate suffix
                    if (cel_sel<used[lane_sel]) begin
                        word[node_of[lane_sel*30+cel_sel]]<=value_in;
                        for (int p=0;p<30;p++)
                            if (p>cel_sel) valid[node_of[lane_sel*30+p]]<=1'b0;
                        used[lane_sel]<={1'b0,cel_sel}+1'b1;
                    end
                end
                default: ;
            endcase
        end
    end
    assign length0=used[0];assign length1=used[1];
    assign length2=used[2];assign length3=used[3];
    always_comb begin
        read_value='0; read_scale='0; read_valid=1'b0;
        if (read_node<120) begin
            read_valid=valid[read_node];
            if (read_valid) read_value=word[read_node];
            for (int l=0;l<4;l++) begin
                for (int p=0;p<30;p++) begin
                    if (node_of[l*30+p]==read_node && read_valid)
                        read_scale=exponent[l];
                end
            end
        end
    end
endmodule
