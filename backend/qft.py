# qft.py
# The Quantum Fourier Transform (QFT), built from scratch with NumPy.
#
# What is the QFT, in plain words?
#   The ordinary (classical) Discrete Fourier Transform (DFT) takes a list of
#   numbers (a "signal") and tells you which repeating patterns / frequencies it
#   is made of. The QFT is the *quantum* version of exactly that same maths: it
#   acts on the amplitudes of a quantum state instead of on a plain list.
#
#   The key idea: if a quantum state hides a repeating pattern (a "period"),
#   the QFT concentrates the amplitudes onto the frequencies of that pattern,
#   so the period becomes easy to read off after a measurement.
#
# Why does it matter?
#   The QFT is the heart of Shor's algorithm. Shor turns "factor a big number"
#   into "find the period of a repeating function", and the QFT is the quantum
#   step that actually extracts that period. Finding the period is what lets
#   Shor break RSA-style encryption far faster than any classical computer.

import numpy as np   # NumPy gives us complex numbers, matrices, and exp()


def qft_matrix(n):
    """Build the n x n Quantum Fourier Transform matrix.

    Here `n` is the *dimension* N of the matrix (the number of basis states).
    The element at row j, column k is:

        (1 / sqrt(N)) * exp(2 * pi * i * j * k / N)

    where N = n and i is the imaginary unit (NumPy writes it as 1j).

    The 1/sqrt(N) out front keeps the transform "unitary" -- meaning it
    preserves total probability, which every valid quantum operation must do.
    """
    N = n  # N is the size of the matrix / the number of amplitudes

    # The "twiddle factor": the basic complex root of unity for this size.
    # Every entry of the matrix is just this number raised to some power.
    # exp(2*pi*i/N) sits on the unit circle, so its powers spin around it.
    omega = np.exp(2j * np.pi / N)

    # Start with an empty N x N matrix of complex numbers, then fill each cell.
    matrix = np.zeros((N, N), dtype=complex)
    for j in range(N):          # j = row index
        for k in range(N):      # k = column index
            # exp(2*pi*i*j*k/N) == omega**(j*k); divide by sqrt(N) to normalise.
            matrix[j, k] = omega ** (j * k) / np.sqrt(N)

    return matrix


def apply_qft(state_vector):
    """Apply the QFT to a state vector and return the transformed vector.

    A quantum state is just a vector of complex amplitudes. Applying a quantum
    gate (the QFT here) means multiplying that vector by the gate's matrix.
    """
    # Make sure we are working with a complex NumPy array.
    state_vector = np.asarray(state_vector, dtype=complex)

    # The matrix must match the length of the state we are transforming.
    N = len(state_vector)

    # Matrix * vector = the new state. This single line *is* the QFT in action.
    return qft_matrix(N) @ state_vector


def qft_demo(dimension):
    """Run a small QFT demonstration on a periodic input signal.

    `dimension` is N, the length of the state vector. (In the API we pass
    N = 2 ** n_qubits, because n qubits describe 2**n basis states.)

    Steps:
      1. Build a simple *periodic* input state -- a "comb" that is non-zero
         every few positions. This mimics the repeating function whose period
         Shor's algorithm wants to discover.
      2. Apply the QFT.
      3. Return the input amplitudes and output amplitudes as magnitudes, so a
         caller can see how the QFT reshapes the signal (it builds sharp peaks
         at the frequencies that correspond to the input's period).
    """
    N = dimension

    # --- Step 1: build a periodic input signal ---------------------------
    # We place a "spike" at every `period`-th position (0, period, 2*period...).
    # This is a classic periodic comb; its QFT shows clear, evenly spaced peaks,
    # which is exactly the period-finding behaviour Shor relies on.
    period = 2  # repeat every 2 slots (N is a power of 2, so this divides N)

    input_state = np.zeros(N, dtype=complex)
    input_state[::period] = 1.0   # set positions 0, 2, 4, ... to amplitude 1

    # Normalise so the probabilities (|amplitude|^2) add up to 1, as a real
    # quantum state must.
    input_state = input_state / np.linalg.norm(input_state)

    # --- Step 2: apply the Quantum Fourier Transform ---------------------
    output_state = apply_qft(input_state)

    # --- Step 3: report magnitudes ---------------------------------------
    # The magnitude (absolute value) of each complex amplitude is what we can
    # actually observe; squaring it would give the measurement probability.
    input_amplitudes = np.abs(input_state)
    output_amplitudes = np.abs(output_state)

    return input_amplitudes, output_amplitudes
