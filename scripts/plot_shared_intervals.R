# Visualization of shared genomic intervals defined by segments from different time points in the same patient

## Input coordinates
# Each y value represents a time point. Coordinates are in base pairs.
d <- read.table(header = TRUE, text = "
y horizonntal_line_left horizonntal_line_rihgt
4 500001     96000000
4 96000001   99000000
4 99000001   130500000
4 130500001  145000000
3 500001     96000000
3 96000001   99000000
3 99000001   126000000
3 126000001  128000000
3 128000001  130500000
3 130500001  135000000
3 135000001  145000000
2 500001     96000000
2 96000001   99000000
2 99000001   126000000
2 126000001  128000000
2 128000001  130500000
2 130500001  135000000
2 135000001  145000000
1 500001     96000000
1 96000001   99000000
1 99000001   126000000
1 126000001  128000000
1 128000001  130500000
1 130500001  135000000
1 135000001  145000000
")

### Number the segments separately within each y row
segment_number <- ave(seq_len(nrow(d)), d$y, FUN = seq_along)
# Alternating colors distinguish adjacent segments and carry no copy-number information.
segment_color <- c("#0072B2", "#D55E00")[1 + (segment_number - 1) %% 2]

left <- d$horizonntal_line_left
right <- d$horizonntal_line_rihgt

plot(NA_real_, NA_real_,
     type = "n",
     xlim = range(left, right),
     ylim = c(0.7, 4.3),
     xlab = "Genomic position (bp)",
     ylab = "y",
     yaxt = "n")
axis(2, at = sort(unique(d$y)), las = 1)

segments(left, d$y, right, d$y, col = segment_color, lwd = 4)

# Mark each segment's start and end
segments(left,  d$y - 0.06, left,  d$y + 0.06, col = "grey25")
segments(right, d$y - 0.06, right, d$y + 0.06, col = "grey25")

