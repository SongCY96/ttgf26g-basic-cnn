// SPDX-License-Identifier: Apache-2.0
`default_nettype none
module cnn_accelerator (
    input  wire              clk,
    input  wire              rst_n,
    input  wire              input_valid,
    input  wire        [2:0] pixel,
    input  wire signed [3:0] weight,
    output reg         [8:0] convolution_result,
    output reg               convolution_done,
    output reg         [8:0] pooling_result,
    output reg               pooling_done
);
    // Isolate both multiplier inputs when idle. Pixel 7 stays positive because
    // it is zero-extended before being interpreted as a signed operand.
    wire signed [3:0] mac_pixel = $signed({1'b0, pixel & {3{input_valid}}});
    wire signed [3:0] mac_weight = weight & {4{input_valid}};
    wire signed [6:0] product = mac_pixel * mac_weight;

    reg signed [6:0] product_q;
    reg              product_valid;
    reg signed [15:0] accumulator;
    reg         [3:0] tap_count;
    wire signed [15:0] extended_product = {{9{product_q[6]}}, product_q};
    wire signed [15:0] next_sum = accumulator + extended_product;
    // A complete sum is in [-504, 441]. Its positive values fit in 9 bits.
    wire [8:0] activated = next_sum[15] ? 9'd0 : next_sum[8:0];

    reg  [1:0] pool_count;
    reg  [8:0] pool_max;
    wire [8:0] updated_max =
        (convolution_result > pool_max) ? convolution_result : pool_max;

    // Reset clears the valid bit. A stale product is never consumed, so
    // the product register needs no reset logic on its data path.
    always @(posedge clk) begin
        if (input_valid)
            product_q <= product;
    end

    always @(posedge clk) begin
        if (!rst_n) begin
            product_valid      <= 1'b0;
            accumulator        <= 16'sd0;
            tap_count          <= 4'd0;
            convolution_result <= 9'd0;
            convolution_done   <= 1'b0;
            pool_count         <= 2'd0;
            pool_max           <= 9'd0;
            pooling_result     <= 9'd0;
            pooling_done       <= 1'b0;
        end else begin
            product_valid    <= input_valid;
            convolution_done <= 1'b0;
            pooling_done     <= 1'b0;

            if (product_valid) begin
                if (tap_count == 4'd8) begin
                    accumulator        <= 16'sd0;
                    tap_count          <= 4'd0;
                    convolution_result <= activated;
                    convolution_done   <= 1'b1;
                end else begin
                    accumulator <= next_sum;
                    tap_count   <= tap_count + 4'd1;
                end
            end

            // Feed the pool from the registered ReLU result after each window.
            if (convolution_done) begin
                if (pool_count == 2'd3) begin
                    pooling_result <= updated_max;
                    pooling_done   <= 1'b1;
                    pool_count     <= 2'd0;
                    pool_max       <= 9'd0;
                end else begin
                    pool_count <= pool_count + 2'd1;
                    pool_max   <= updated_max;
                end
            end
        end
    end
endmodule
`default_nettype wire
