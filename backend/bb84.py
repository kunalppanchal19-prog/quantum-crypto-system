# bb84.py
# A simple simulation of the BB84 Quantum Key Distribution (QKD) protocol.
# BB84 lets Alice send a secret key to Bob. If an eavesdropper (Eve) listens
# in, she unavoidably disturbs the qubits, which shows up as errors so Alice
# and Bob can DETECT her.

import numpy as np  # NumPy gives us easy random number generation

# The two "bases" used in BB84:
#   'Z' is the rectilinear basis (think | and -)
#   'X' is the diagonal basis (think / and \)
BASES = ['Z', 'X']


def generate_random_bits(n):
    """Return a list of n random bits (each one is 0 or 1)."""
    # np.random.randint(0, 2) gives a random number that is 0 or 1.
    return [int(np.random.randint(0, 2)) for _ in range(n)]


def generate_random_bases(n):
    """Return a list of n random bases (each one is 'Z' or 'X')."""
    # np.random.choice(BASES) randomly picks 'Z' or 'X'.
    return [np.random.choice(BASES) for _ in range(n)]


def measure_bit(bit, send_basis, measure_basis):
    """Measure one bit. Correct only when the bases match."""
    # If the measuring basis matches the sending basis, we read the true bit.
    if send_basis == measure_basis:
        return bit

    # If the bases are different, measuring in the wrong basis gives a
    # completely random result (0 or 1).
    return int(np.random.randint(0, 2))


def run_bb84(n, eavesdropper=False):
    """Run the full BB84 protocol for n qubits, optionally with Eve."""
    # --- Alice's side ---
    # Alice picks her secret random bits and a random basis for each bit.
    alice_bits = generate_random_bits(n)
    alice_bases = generate_random_bases(n)

    # 'transmitted' holds the bit/basis that actually travels down the channel.
    # Normally this is exactly what Alice sent.
    transmitted_bits = list(alice_bits)
    transmitted_bases = list(alice_bases)

    # --- Eve's side (only if there is an eavesdropper) ---
    if eavesdropper:
        # Eve does not know Alice's bases, so she guesses her own at random.
        eve_bases = generate_random_bases(n)

        # Eve measures each qubit, then resends what SHE measured.
        # Measuring in the wrong basis disturbs the qubit (introduces errors).
        eve_results = []
        for i in range(n):
            measured = measure_bit(alice_bits[i], alice_bases[i], eve_bases[i])
            eve_results.append(measured)

        # Eve resends the bits SHE measured, using HER bases.
        transmitted_bits = eve_results
        transmitted_bases = eve_bases

    # --- Bob's side ---
    # Bob also picks a random basis for each incoming qubit.
    bob_bases = generate_random_bases(n)

    # Bob measures each qubit that reached him.
    bob_results = []
    for i in range(n):
        measured = measure_bit(transmitted_bits[i], transmitted_bases[i], bob_bases[i])
        bob_results.append(measured)

    # --- Sifting: keep only bits where Alice's and Bob's bases matched ---
    sifted_key_alice = []
    sifted_key_bob = []
    for i in range(n):
        # Compare the basis Alice ORIGINALLY used with Bob's basis.
        if alice_bases[i] == bob_bases[i]:
            sifted_key_alice.append(alice_bits[i])
            sifted_key_bob.append(bob_results[i])

    # --- Error rate: how often Bob's sifted bit differs from Alice's ---
    sifted_length = len(sifted_key_alice)
    if sifted_length > 0:
        # Count the positions where the two sifted keys disagree.
        errors = sum(1 for a, b in zip(sifted_key_alice, sifted_key_bob) if a != b)
        error_rate = errors / sifted_length
    else:
        # Avoid dividing by zero if no bases happened to match.
        error_rate = 0.0

    # Return everything useful as a dictionary.
    return {
        "alice_bits": alice_bits,
        "bob_results": bob_results,
        "sifted_key_alice": sifted_key_alice,
        "sifted_key_bob": sifted_key_bob,
        "sifted_length": sifted_length,
        "error_rate": error_rate,
    }


# This block only runs when you run the file directly (python bb84.py).
if __name__ == "__main__":
    # A simple helper to read the error rate and print a clear verdict.
    def report(result):
        rate = result["error_rate"]
        print(f"  sifted key length: {result['sifted_length']}")
        print(f"  error rate: {rate * 100:.1f}%")
        # A low error rate means the channel was not tampered with.
        if rate < 0.15:
            print("  Channel secure")
        else:
            print("  EVE DETECTED!")

    # --- Run 1: no eavesdropper (error rate should be near 0%) ---
    print("Run 1: BB84 with NO eavesdropper")
    result_safe = run_bb84(50, eavesdropper=False)
    report(result_safe)

    print()  # blank line to separate the output

    # --- Run 2: with eavesdropper (error rate should be roughly 25%) ---
    print("Run 2: BB84 WITH eavesdropper (Eve)")
    result_eve = run_bb84(50, eavesdropper=True)
    report(result_eve)
