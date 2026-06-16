"""
Grover's Algorithm Simulation (Quantum Search)
==============================================

Grover's algorithm is a quantum algorithm that searches an unsorted list of
N items to find one "marked" (secret) item. A classical computer has to check
items one by one, so in the worst case it needs N checks. Grover's algorithm
finds the answer in roughly sqrt(N) steps -- a famous "quadratic speedup".

This file does NOT need a real quantum computer. We simulate the math behind
the algorithm using NumPy arrays. The "quantum state" is just a list of numbers
called amplitudes. Each amplitude is linked to one item in our search space.
The probability of measuring an item equals its amplitude squared.

The algorithm works by "amplitude amplification": every iteration nudges the
amplitude of the secret item higher and pushes the others lower, until the
secret item is almost certain to be the one we measure.
"""

import numpy as np  # NumPy gives us fast array math (vectors, mean, etc.)


def grover_search(n_items, secret_index):
    """
    Run Grover's search over a space of `n_items` to find `secret_index`.

    Parameters
    ----------
    n_items : int
        The size of the search space. Use a power of 2 (8, 16, 32, ...).
    secret_index : int
        The position of the "marked" item we are searching for.

    Returns
    -------
    probabilities : np.ndarray
        Array of length n_items. probabilities[i] is the chance of measuring i.
    iterations : int
        The number of Grover iterations we performed.
    """

    # STEP 1: Build an equal superposition.
    # Every item starts with the SAME amplitude: 1 / sqrt(n_items).
    # Squaring that gives 1/n_items, so at the start every item is equally
    # likely to be measured (a uniform "I have no idea where it is" state).
    amplitude = 1.0 / np.sqrt(n_items)            # the shared starting amplitude
    state = np.full(n_items, amplitude)           # fill an array with that value

    # STEP 2: Work out the optimal number of iterations.
    # Too few and the secret isn't amplified enough; too many and we actually
    # "overshoot" and the probability starts dropping again. The sweet spot is
    # about (pi/4) * sqrt(n_items), rounded to a whole number.
    iterations = round((np.pi / 4) * np.sqrt(n_items))

    # STEP 3: Repeat the oracle + diffusion steps the optimal number of times.
    for _ in range(iterations):

        # --- ORACLE STEP ---
        # The oracle "marks" the secret item by flipping the sign of its
        # amplitude (multiply by -1). It doesn't change the probability yet
        # (squaring removes the minus sign), but it tags the secret so the
        # next step can treat it differently from everything else.
        state[secret_index] = -state[secret_index]

        # --- DIFFUSION STEP (reflection about the average) ---
        # First find the average (mean) of all the amplitudes. Because the
        # secret amplitude is now negative, this average is pulled slightly
        # lower than the others.
        mean = np.mean(state)

        # Now reflect every amplitude about that mean:
        #     new_amplitude = 2 * mean - old_amplitude
        # Items above the mean get pushed toward/below it, and the secret
        # (which is below the mean) gets flipped to well ABOVE it. The net
        # effect: the secret amplitude grows, all the others shrink.
        state = 2 * mean - state

    # STEP 4: Convert amplitudes into probabilities.
    # The chance of measuring an item is its amplitude squared. After enough
    # iterations, the secret item's probability should be very close to 1.
    probabilities = state ** 2

    return probabilities, iterations


def run_and_report(n_items, secret_index):
    """
    Run Grover's search, find the most likely item, and report the result.

    Uses np.argmax to find which index ended up with the highest probability,
    then checks whether that matches the secret we were searching for.
    """

    # Run the search to get the probability of every item.
    probabilities, iterations = grover_search(n_items, secret_index)

    # np.argmax returns the index of the largest value -- i.e. the item the
    # quantum computer is most likely to "measure" / collapse to.
    found_index = np.argmax(probabilities)

    # Did the algorithm point us at the right item?
    success = (found_index == secret_index)

    # Print a friendly summary of this run.
    print(f"Search space size      : {n_items} items")
    print(f"Secret (marked) index  : {secret_index}")
    print(f"Grover iterations used : {iterations}")
    print(f"Probability of secret  : {probabilities[secret_index]:.4f}")
    print(f"Most likely index found: {found_index}")
    print(f"Found the secret?      : {'YES' if success else 'NO'}")

    # Compare the workload: classical search vs Grover's quantum search.
    classical_checks = n_items                      # worst case: check them all
    grover_checks = iterations                       # ~ sqrt(n_items)
    print(f"Classical worst case   : up to {classical_checks} checks")
    print(f"Grover needed only     : {grover_checks} iterations (~sqrt of {n_items})")

    return found_index, success


if __name__ == "__main__":
    # ---------------------------------------------------------------
    # DEMO 1: Search 8 items for the secret at index 5.
    # ---------------------------------------------------------------
    print("=" * 50)
    print("DEMO 1: Grover's search over 8 items")
    print("=" * 50)
    run_and_report(n_items=8, secret_index=5)

    print()  # blank line between demos

    # ---------------------------------------------------------------
    # DEMO 2: Search 16 items for the secret at index 10.
    # ---------------------------------------------------------------
    print("=" * 50)
    print("DEMO 2: Grover's search over 16 items")
    print("=" * 50)
    run_and_report(n_items=16, secret_index=10)
