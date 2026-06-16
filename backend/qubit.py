# qubit.py
# A simple, beginner-friendly Qubit class built with NumPy.
# A qubit is the basic unit of quantum information.
# We represent it as 2 complex numbers: [a, b]
#   a -> probability amplitude of measuring state |0>
#   b -> probability amplitude of measuring state |1>

import numpy as np  # NumPy helps us work with arrays of numbers easily


class Qubit:
    """A very simple qubit represented by two complex numbers [a, b]."""

    def __init__(self, a, b):
        # Store the two amplitudes inside a NumPy array of complex numbers.
        # dtype=complex tells NumPy these can have real and imaginary parts.
        self.state = np.array([a, b], dtype=complex)

    @staticmethod
    def zero():
        """Create a qubit in state |0>, which is [1, 0]."""
        # Amplitude of |0> is 1 (100% chance), amplitude of |1> is 0.
        return Qubit(1, 0)

    @staticmethod
    def one():
        """Create a qubit in state |1>, which is [0, 1]."""
        # Amplitude of |0> is 0, amplitude of |1> is 1 (100% chance).
        return Qubit(0, 1)

    def show(self):
        """Print the qubit state in a nice, readable way."""
        # self.state[0] is the amplitude 'a' for |0>.
        # self.state[1] is the amplitude 'b' for |1>.
        a = self.state[0]
        b = self.state[1]

        # Print the raw amplitudes so the user can see the numbers.
        print("Qubit state:")
        print(f"  |0> amplitude (a) = {a}")
        print(f"  |1> amplitude (b) = {b}")

        # Write it in the common quantum notation:  a|0> + b|1>
        print(f"  state vector = {a}|0> + {b}|1>")

        # The probability of measuring a state is the amplitude squared
        # (|a|^2 and |b|^2). abs() handles complex numbers correctly.
        prob_zero = abs(a) ** 2
        prob_one = abs(b) ** 2
        print(f"  probability of |0> = {prob_zero:.2f}")
        print(f"  probability of |1> = {prob_one:.2f}")


# This block only runs when you run the file directly (python qubit.py).
# It is a quick demo so beginners can see the class in action.
if __name__ == "__main__":
    # Make a qubit in state |0> and show it.
    q0 = Qubit.zero()
    q0.show()

    print()  # blank line to separate the output

    # Make a qubit in state |1> and show it.
    q1 = Qubit.one()
    q1.show()
