class EMAFilter:
    """
    Exponential Moving Average filter.

    Used to reduce frame-to-frame noise
    in estimated joint angles.
    """

    def __init__(self, alpha=0.4):

        if not 0 < alpha <= 1:
            raise ValueError(
                "alpha must be between 0 and 1"
            )

        self.alpha = alpha
        self.previous = None

    def update(self, value):

        # Ignore invalid measurements
        if value is None:
            return None

        # First valid measurement
        if self.previous is None:
            self.previous = value
            return value

        # EMA equation:
        #
        # filtered =
        #     alpha * current
        #     + (1-alpha) * previous

        filtered = (
            self.alpha * value
            + (1 - self.alpha) * self.previous
        )

        self.previous = filtered

        return filtered

    def reset(self):
        """
        Reset the filter state.
        """
        self.previous = None

        