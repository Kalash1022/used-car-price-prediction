"""Multiple linear regression trained with unregularized batch gradient descent."""

from car_price_ml.models.linear.model import LinearRegression


class OrdinaryLinearRegression(LinearRegression):
    def __init__(self, learning_rate=0.03, max_iterations=10000, tolerance=1e-6, ridge=0.0):
        if ridge != 0.0:
            raise ValueError("Ordinary linear regression requires ridge=0")
        super().__init__(learning_rate, max_iterations, tolerance, ridge=0.0)
