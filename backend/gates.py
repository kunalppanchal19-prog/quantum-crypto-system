# gates.py
# Quantum gates built with NumPy.
# A quantum gate is just a small matrix that we multiply with a qubit's
# state to transform it into a new state.

import numpy as np  # NumPy gives us matrices and matrix multiplication
from qubit import Qubit  # Reuse the Qubit class we built in qubit.py

# The Hadamard gate (H) creates an equal "superposition".
# It is a 2x2 matrix: (1/sqrt(2)) * [[1, 1], [1, -1]]
# 1/sqrt(2) is a scaling factor that keeps the probabilities adding up to 1.
H = (1 / np.sqrt(2)) * np.array([[1, 1],
                                 [1, -1]], dtype=complex)


def apply_hadamard(qubit):
    """Apply the Hadamard gate to a qubit and return a new qubit."""
    # Matrix-multiply the H gate with the qubit's state vector.
    # The @ symbol means "matrix multiplication" in NumPy.
    new_state = H @ qubit.state

    # Build and return a brand new Qubit from the resulting amplitudes.
    # new_state[0] is the new |0> amplitude, new_state[1] the new |1> amplitude.
    return Qubit(new_state[0], new_state[1])


# The Pauli-X gate is the quantum version of a NOT gate.
# It flips |0> into |1> and |1> into |0>.
# It is a 2x2 matrix: [[0, 1], [1, 0]]
X = np.array([[0, 1],
              [1, 0]], dtype=complex)


def apply_x(qubit):
    """Apply the Pauli-X (NOT) gate to a qubit and return a new qubit."""
    # Matrix-multiply the X gate with the qubit's state vector.
    new_state = X @ qubit.state

    # Build and return a new Qubit from the flipped amplitudes.
    return Qubit(new_state[0], new_state[1])


# The Pauli-Z gate is a "phase flip" gate.
# It leaves |0> unchanged but flips the sign of the |1> amplitude.
# It is a 2x2 matrix: [[1, 0], [0, -1]]
Z = np.array([[1, 0],
              [0, -1]], dtype=complex)


def apply_z(qubit):
    """Apply the Pauli-Z (phase flip) gate to a qubit and return a new qubit."""
    # Matrix-multiply the Z gate with the qubit's state vector.
    new_state = Z @ qubit.state

    # Build and return a new Qubit from the resulting amplitudes.
    return Qubit(new_state[0], new_state[1])


# This block only runs when you run the file directly (python gates.py).
if __name__ == "__main__":
    # Step 1: create a qubit in state |0>.
    q = Qubit.zero()
    print("Before Hadamard:")
    q.show()

    print()  # blank line to separate the output

    # Step 2: apply the Hadamard gate to put it into superposition.
    q_after = apply_hadamard(q)
    print("After Hadamard (should be 50-50 superposition):")
    q_after.show()

    print()  # blank line to separate the output

    # Step 3: apply the X gate to |0> (it should flip to |1>).
    q_x = apply_x(Qubit.zero())
    print("After X gate on |0> (should become |1>):")
    q_x.show()

    print()  # blank line to separate the output

    # Step 4: apply the Z gate to |1> (it should flip the sign of |1>).
    q_z = apply_z(Qubit.one())
    print("After Z gate on |1> (should flip the sign to -1):")
    q_z.show()
