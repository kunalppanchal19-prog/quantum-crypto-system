# measurement.py
# A simple quantum measurement system built with NumPy.
# In real quantum physics, measuring a qubit gives a random result (0 or 1),
# and the chance of each result depends on the qubit's amplitudes.

import numpy as np  # NumPy gives us math tools and random choices
from qubit import Qubit  # Reuse the Qubit class we built in qubit.py


def measure(qubit):
    """Measure a qubit once and return 0 or 1 (randomly, based on probability)."""
    # Pull out the two amplitudes from the qubit's state.
    a = qubit.state[0]  # amplitude of |0>
    b = qubit.state[1]  # amplitude of |1>

    # The probability of each result is the amplitude squared.
    # abs() works correctly even when the amplitudes are complex numbers.
    prob_zero = abs(a) ** 2  # chance of measuring 0
    prob_one = abs(b) ** 2   # chance of measuring 1

    # Randomly pick 0 or 1, weighted by the probabilities above.
    # p=[prob_zero, prob_one] tells np.random.choice how likely each option is.
    result = np.random.choice([0, 1], p=[prob_zero, prob_one])

    # Return the measured value (a plain Python int).
    return int(result)


def measure_many(qubit, shots):
    """Measure the same qubit 'shots' times and count how often we get 0 and 1."""
    # Start a counter dictionary: zero 0s and zero 1s so far.
    counts = {0: 0, 1: 0}

    # Repeat the measurement 'shots' times.
    for _ in range(shots):
        # Measurement collapses a qubit, so we make a FRESH copy each time
        # using the original amplitudes. This keeps every shot independent.
        fresh_qubit = Qubit(qubit.state[0], qubit.state[1])

        # Measure the fresh copy and record the result.
        result = measure(fresh_qubit)
        counts[result] += 1  # add 1 to the matching counter

    # Return the totals, e.g. {0: 512, 1: 488}.
    return counts


# This block only runs when you run the file directly (python measurement.py).
if __name__ == "__main__":
    # We import here so this gate function is available in the demo.
    from gates import apply_hadamard

    # Step 1: create a qubit in state |0>.
    q = Qubit.zero()

    # Step 2: apply Hadamard to make it a 50-50 superposition.
    q = apply_hadamard(q)

    # Step 3: measure that superposition qubit 1000 times.
    shots = 1000
    counts = measure_many(q, shots)

    # Step 4: print the results (should be roughly 500 zeros and 500 ones).
    print(f"Measured {shots} times:")
    print(f"  got 0: {counts[0]} times")
    print(f"  got 1: {counts[1]} times")
