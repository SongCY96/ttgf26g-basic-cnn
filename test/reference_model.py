"""Integer reference for streamed CNN operations and result timing."""


def convolution(window):
    """Sum the products in one raster-order 3-by-3 window."""
    if len(window) != 9:
        raise ValueError("convolution needs nine pixel/weight pairs")
    return sum(pixel * weight for pixel, weight in window)


def relu(value):
    return max(0, value)


def max_pool(activations):
    """Reduce one raster-order 2-by-2 group of activated windows."""
    if len(activations) != 4:
        raise ValueError("pooling needs four activations")
    return max(activations)


class StreamReference:
    """Batch input samples and schedule observations on rising edges."""

    def __init__(self):
        self.edge = 0
        self.clear()

    def clear(self):
        self.window = []
        self.activations = []
        self.conv_updates = {}
        self.pool_updates = {}
        self.conv_output = 0
        self.pool_output = 0

    def step(self, pixel, weight, valid, enabled, reset):
        self.edge += 1
        if reset:
            self.clear()
            return 0, 0, False, False

        if valid and enabled:
            self.window.append((pixel, weight))
            if len(self.window) == 9:
                activated = relu(convolution(self.window))
                self.conv_updates[self.edge + 1] = activated
                self.window.clear()
                self.activations.append(activated)
                if len(self.activations) == 4:
                    self.pool_updates[self.edge + 2] = max_pool(self.activations)
                    self.activations.clear()

        conv_done = self.edge in self.conv_updates
        pool_done = self.edge in self.pool_updates
        self.conv_output = self.conv_updates.pop(self.edge, self.conv_output)
        self.pool_output = self.pool_updates.pop(self.edge, self.pool_output)
        return self.conv_output, self.pool_output, conv_done, pool_done
