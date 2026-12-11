// SPDX-License-Identifier: Apache-2.0
`default_nettype none
module tt_um_songcy96_basic_cnn (
    input  wire [7:0] ui_in,
    output wire [7:0] uo_out,
    input  wire [7:0] uio_in,
    output wire [7:0] uio_out,
    output wire [7:0] uio_oe,
    input  wire       ena,
    input  wire       clk,
    input  wire       rst_n
);
    wire [8:0] convolution_result;
    wire [8:0] pooling_result;
    wire convolution_done, pooling_done;
    wire [8:0] selected_result = uio_in[3] ? pooling_result : convolution_result;

    cnn_accelerator cnn (
        .clk(clk),
        .rst_n(rst_n),
        .input_valid(ena & ui_in[7]),
        .pixel(ui_in[2:0]),
        .weight(ui_in[6:3]),
        .convolution_result(convolution_result),
        .convolution_done(convolution_done),
        .pooling_result(pooling_result),
        .pooling_done(pooling_done)
    );

    assign uo_out = selected_result[7:0];
    assign uio_out = {5'b0, pooling_done, convolution_done, selected_result[8]};
    assign uio_oe = 8'b0000_0111;

    wire _unused = &{uio_in[7:4], uio_in[2:0], 1'b0};
endmodule
`default_nettype wire
