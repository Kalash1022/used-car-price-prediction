"""Multiple linear regression with a strictly positive L2 penalty."""

import math

from car_price_ml.models.linear.model import LinearRegression


class RidgeRegression(LinearRegression):
    def __init__(self, learning_rate=0.03, max_iterations=10000, tolerance=1e-6, ridge=0.01):
        if not math.isfinite(ridge) or ridge <= 0:
            raise ValueError("Ridge regression requires a positive finite ridge parameter")
        super().__init__(learning_rate, max_iterations, tolerance, ridge)
