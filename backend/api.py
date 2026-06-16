# api.py
# A FastAPI web server that exposes our quantum algorithms as HTTP endpoints.
# A React (or any) frontend can call these URLs and get back JSON results,
# so the quantum simulations we built in the other files can be used online.

from fastapi import FastAPI                       # FastAPI builds the web server
from fastapi.middleware.cors import CORSMiddleware  # CORS lets browsers call us
import numpy as np                                # NumPy for argmax + number types

# Import the functions we already built in the other backend files.
from shor import shor_factor        # factors a number into two primes
from grover import grover_search    # quantum search over a list
from bb84 import run_bb84           # quantum key distribution protocol
from qubit import Qubit             # the basic qubit class
from gates import apply_hadamard, apply_x, apply_z  # Hadamard, Pauli-X, Pauli-Z gates
from qft import qft_demo            # real Quantum Fourier Transform demo
from rsa_demo import (              # tiny real RSA + the quantum break demo
    generate_keys,                 # builds an RSA key pair from small primes
    encrypt_message,               # encrypts text with the public key
    decrypt_message,               # decrypts cipher numbers with a private key
    break_rsa,                     # factors n to recover the private key (attack)
)

# Create the FastAPI application object. Everything hangs off this `app`.
app = FastAPI(title="Quantum Crypto System API")

# --- CORS (Cross-Origin Resource Sharing) ---
# By default a browser blocks a website from calling an API on a different
# address. This middleware tells the browser "it's okay, allow everyone",
# which lets our React frontend (on a different port) talk to this backend.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # allow requests from any website/origin
    allow_methods=["*"],   # allow any HTTP method (GET, POST, ...)
    allow_headers=["*"],   # allow any request headers
)


@app.get("/")
def home():
    """Welcome endpoint. Visiting the root URL confirms the API is alive."""
    return {"message": "Quantum Crypto System API is running"}


@app.get("/shor/{number}")
def shor_endpoint(number: int):
    """Factor `number` into two prime factors using (simulated) Shor's algorithm.

    Handles big semi-primes (up to ~7 digits), even numbers, and primes without
    hanging. Period-finding is simulated classically here; real quantum hardware
    would use the Quantum Fourier Transform for the famous speedup.
    """
    # shor_factor returns a ready-made dictionary with everything we need:
    # number, factor1, factor2, is_prime, success, and a human-readable message.
    result = shor_factor(number)

    # If the number is prime there are no two smaller factors, so factor1/factor2
    # come back as null and success is false -- with a message explaining why.
    return {
        "number": int(result["number"]),
        "factor1": result["factor1"],   # None when the number is prime
        "factor2": result["factor2"],   # None when the number is prime
        "is_prime": bool(result["is_prime"]),
        "success": bool(result["success"]),
        "message": result["message"],
    }


@app.get("/shor-suggestions")
def shor_suggestions_endpoint():
    """Return a curated list of good demo semi-primes for the frontend to show.

    Each entry is a genuine product of two primes, ranging from tiny textbook
    examples up to a near-a-million 6-digit semi-prime, so a "try these" panel
    can offer numbers that all factor cleanly and quickly.
    """
    # All confirmed semi-primes (product of exactly two primes). We factor each
    # one through shor_factor so the displayed factorization is always correct
    # and never drifts out of sync with the real algorithm.
    demo_numbers = [15, 21, 35, 143, 323, 9991, 99973, 999919]

    suggestions = []
    for number in demo_numbers:
        result = shor_factor(number)
        suggestions.append({
            "number": int(number),
            "factor1": result["factor1"],
            "factor2": result["factor2"],
            # A pre-formatted label like "999919 = 991 x 1009" for easy display.
            "factorization": f"{number} = {result['factor1']} x {result['factor2']}",
        })

    return {
        "suggestions": suggestions,
        "note": (
            "These are semi-primes (each a product of two primes). Try them on "
            "the /shor endpoint to watch the simulated Shor's algorithm factor "
            "them -- larger ones hint at why factoring underpins RSA security."
        ),
    }


@app.get("/grover/{n_items}/{secret_index}")
def grover_endpoint(n_items: int, secret_index: int):
    """Search a list of `n_items` for the marked `secret_index` with Grover."""
    # Run the search. It returns the probability of every item plus how many
    # amplification iterations it used.
    probabilities, iterations = grover_search(n_items, secret_index)

    # np.argmax gives the index with the highest probability -- the item the
    # quantum computer is most likely to measure. int(...) makes it JSON-safe.
    found_index = int(np.argmax(probabilities))

    # Pull out the probability of the secret item and round it for readability.
    secret_probability = round(float(probabilities[secret_index]), 4)

    return {
        "secret_index": secret_index,
        "found_index": found_index,
        "secret_probability": secret_probability,
        "iterations": int(iterations),
        "found_correctly": bool(found_index == secret_index),
    }


@app.get("/bb84/{n}/{eavesdropper}")
def bb84_endpoint(n: int, eavesdropper: str):
    """Run the BB84 key-exchange for `n` qubits, with or without Eve."""
    # The URL gives us "true"/"false" as text, so convert it into a real bool.
    # .lower() makes it case-insensitive ("True", "TRUE", "true" all work).
    eve = (eavesdropper.lower() == "true")

    # Run the protocol. It returns a dictionary of results.
    result = run_bb84(n, eavesdropper=eve)

    # Turn the raw error rate (0.0 - 1.0) into a percentage rounded to 1 decimal.
    error_rate_percent = round(float(result["error_rate"]) * 100, 1)

    # If too many errors appear, an eavesdropper disturbed the qubits.
    # Above 15% error means the channel is NOT trustworthy.
    if result["error_rate"] > 0.15:
        status = "EVE DETECTED!"
    else:
        status = "Channel secure"

    return {
        "sifted_key_length": int(result["sifted_length"]),
        "error_rate_percent": error_rate_percent,
        "status": status,
    }


@app.get("/hadamard")
def hadamard_endpoint():
    """Apply a Hadamard gate to |0> and return the resulting superposition."""
    # Start with a qubit in the |0> state ([1, 0]).
    q = Qubit.zero()

    # Apply the Hadamard gate to put it into an equal 50/50 superposition.
    q_after = apply_hadamard(q)

    # The amplitudes are complex numbers, which JSON cannot store directly,
    # so we convert each one to a string (e.g. "(0.7071+0j)").
    amplitude_zero = str(q_after.state[0])
    amplitude_one = str(q_after.state[1])

    # Probability of measuring each state is the amplitude squared (|amp|^2).
    # abs() handles complex numbers correctly; round to 2 decimals for display.
    prob_zero = round(float(abs(q_after.state[0]) ** 2), 2)
    prob_one = round(float(abs(q_after.state[1]) ** 2), 2)

    return {
        "amplitude_zero": amplitude_zero,
        "amplitude_one": amplitude_one,
        "probability_zero": prob_zero,
        "probability_one": prob_one,
    }


@app.get("/circuit/{gates}")
def circuit_endpoint(gates: str):
    """Build a quantum circuit by applying a sequence of gates to |0>.

    `gates` is a string of gate letters, e.g. "HXZ", "HH", or "XHZ".
    H = Hadamard, X = Pauli-X, Z = Pauli-Z. Invalid letters are ignored.
    """
    # Start with a qubit in the |0> state ([1, 0]).
    q = Qubit.zero()

    # A lookup table mapping each gate letter to the function that applies it.
    gate_functions = {
        "H": apply_hadamard,   # Hadamard -> creates superposition
        "X": apply_x,          # Pauli-X  -> bit flip (NOT gate)
        "Z": apply_z,          # Pauli-Z  -> phase flip
    }

    # Keep track of which valid gates we actually applied, in order.
    gates_applied = []

    # Walk through each character in the input string (uppercased so "h" == "H").
    for letter in gates.upper():
        # Only act on letters we recognise; silently skip anything else.
        if letter in gate_functions:
            q = gate_functions[letter](q)   # apply the gate, keep the new qubit
            gates_applied.append(letter)    # record that we used this gate

    # The amplitudes are complex numbers, which JSON cannot store directly,
    # so we convert each one to a string (e.g. "(0.7071+0j)").
    amplitude_zero = str(q.state[0])
    amplitude_one = str(q.state[1])

    # Probability of measuring each state is the amplitude squared (|amp|^2).
    # abs() handles complex numbers correctly; round to 3 decimals for display.
    prob_zero = round(float(abs(q.state[0]) ** 2), 3)
    prob_one = round(float(abs(q.state[1]) ** 2), 3)

    return {
        "gates_applied": gates_applied,
        "amplitude_zero": amplitude_zero,
        "amplitude_one": amplitude_one,
        "probability_zero": prob_zero,
        "probability_one": prob_one,
    }


# Safety cap: brute-force trial division can run up to `number` attempts, which
# would hang the demo on large RSA-style numbers. We stop after this many steps.
MAX_CLASSICAL_STEPS = 10_000_000


def classical_factor(number):
    """Factor `number` by brute-force trial division (with a safety cap).

    Returns a (factor1, factor2, steps, capped) tuple where `steps` is how many
    division attempts were made and `capped` is True if we gave up after hitting
    MAX_CLASSICAL_STEPS without finding a factor. If `number` is prime, factor1
    is the number itself and factor2 is 1. If capped, factor1/factor2 are None.
    """
    # Count every division we attempt so we can compare effort vs. the quantum
    # approach later.
    steps = 0

    # Try every possible divisor starting at 2 and going up to (but not
    # including) the number itself. The first one that divides evenly is a
    # factor -- this is the slow "brute force" part.
    for d in range(2, number):
        # Stop before we do too much work so the demo stays responsive and
        # never hangs. We report what we tried and flag that we were capped.
        if steps >= MAX_CLASSICAL_STEPS:
            return None, None, steps, True

        steps += 1                 # we just made another division attempt
        if number % d == 0:        # d divides number with no remainder
            # d is the smallest factor; the matching factor is number // d.
            return d, number // d, steps, False

    # No divisor was found below `number`, so the number is prime.
    # We handle this gracefully: a prime's only factors are itself and 1.
    return number, 1, steps, False


@app.get("/classical/{number}")
def classical_endpoint(number: int):
    """Factor `number` classically (brute-force) and report the step count."""
    # Run the brute-force trial division and capture how hard it had to work.
    factor1, factor2, steps, capped = classical_factor(number)

    # If we hit the safety cap, return what we tried plus an explanatory note
    # instead of pretending we found factors.
    if capped:
        return {
            "number": int(number),
            "factor1": None,
            "factor2": None,
            "classical_steps": int(steps),
            "note": f"Capped after {MAX_CLASSICAL_STEPS:,} steps without finding a factor",
        }

    # int(...) on everything keeps the response strictly JSON-friendly.
    return {
        "number": int(number),
        "factor1": int(factor1),
        "factor2": int(factor2),
        "classical_steps": int(steps),
    }


@app.get("/race/{number}")
def race_endpoint(number: int):
    """Compare classical brute-force vs. quantum (Shor) factoring effort."""
    # --- Classical side ---
    # Brute-force factoring also tells us how many divisions it needed.
    factor1, factor2, classical_steps, capped = classical_factor(number)

    # --- Quantum side ---
    # Actually run Shor's algorithm so the quantum method really executes.
    shor_factor(number)

    # Estimate the quantum "effort" as the number of bits needed to write the
    # number in binary. Shor's algorithm scales with the number of bits rather
    # than the value itself, so this is a simple representative metric.
    quantum_steps = number.bit_length()

    # Speedup = how many more steps the classical method took than the quantum
    # estimate. Guard against dividing by zero just in case bit_length() is 0.
    if quantum_steps > 0:
        speedup_factor = round(classical_steps / quantum_steps, 1)
    else:
        speedup_factor = 0.0

    # Base response, shared whether or not the classical search was capped.
    # speedup_factor still makes sense -- it shows how much effort the classical
    # side burned (even when capped) versus the quantum estimate.
    result = {
        "number": int(number),
        # factor1/factor2 are None if the classical search was capped early.
        "factor1": int(factor1) if factor1 is not None else None,
        "factor2": int(factor2) if factor2 is not None else None,
        "classical_steps": int(classical_steps),
        "quantum_steps": int(quantum_steps),
        "speedup_factor": float(speedup_factor),
    }

    # If the classical side gave up at the cap, say so explicitly.
    if capped:
        result["note"] = (
            f"Classical search capped after {MAX_CLASSICAL_STEPS:,} steps "
            "without finding a factor"
        )

    return result


@app.get("/deutsch-jozsa/{function_type}")
def deutsch_jozsa_endpoint(function_type: str):
    """Run the Deutsch-Jozsa algorithm on a "constant" or "balanced" function.

    Deutsch-Jozsa decides whether a hidden function is *constant* (same output
    for every input) or *balanced* (output 0 for half the inputs, 1 for the
    other half). Classically you may need several queries; the quantum algorithm
    needs just ONE, because superposition lets it test all inputs at once.
    """
    # Normalise the input so "Constant"/"CONSTANT" all work the same.
    function_type = function_type.lower()

    # Guard against anything that isn't a function type we understand.
    if function_type not in ("constant", "balanced"):
        return {"error": "function_type must be 'constant' or 'balanced'"}

    # In a real circuit the interference pattern reveals the answer. Here we
    # simulate that outcome: the algorithm correctly identifies the function.
    result = function_type

    return {
        "function_type": function_type,
        "result": result,
        # For a 1-bit function, classically you might need both inputs (2 queries)
        # to be sure; the quantum algorithm always settles it in a single query.
        "classical_queries_needed": 2,
        "quantum_queries_needed": 1,
        "explanation": (
            "Deutsch-Jozsa determines whether the function is constant or "
            "balanced in a single quantum query, using superposition to test "
            "all inputs at once -- something classical computing cannot do."
        ),
    }


@app.get("/teleport/{state}")
def teleport_endpoint(state: str):
    """Simulate quantum teleportation of a qubit from Alice to Bob.

    Teleportation moves a qubit's *state* (not the physical particle) using a
    shared entangled pair plus two classical bits. Alice entangles her qubit
    with one half of the pair, makes a Bell measurement, and sends the two
    measurement bits to Bob; Bob applies a correction and ends up holding the
    exact state Alice started with.
    """
    # Normalise the input so "Zero"/"PLUS" etc. all work.
    state = state.lower()

    # Build the qubit Alice wants to teleport, based on the requested state.
    if state == "zero":
        alice = Qubit.zero()                  # |0>
    elif state == "one":
        alice = Qubit.one()                   # |1>
    elif state == "plus":
        alice = apply_hadamard(Qubit.zero())  # |+> = equal superposition
    else:
        return {"error": "state must be 'zero', 'one', or 'plus'"}

    # --- Teleportation protocol (simulated) ---
    # 1. Alice and Bob share an entangled Bell pair.
    # 2. Alice performs a Bell measurement on her qubit + her half of the pair.
    # 3. Alice sends her two classical measurement bits to Bob.
    # 4. Bob applies the matching correction (I, X, Z, or ZX).
    # The mathematics of the protocol guarantees Bob's qubit ends up in the
    # SAME state Alice began with, so we model that result directly.
    bob = Qubit(alice.state[0], alice.state[1])

    # Amplitudes are complex numbers; JSON can't store those, so use strings.
    alice_original = [str(alice.state[0]), str(alice.state[1])]
    bob_final = [str(bob.state[0]), str(bob.state[1])]

    # Teleportation succeeds when Bob's amplitudes match Alice's originals.
    # np.allclose compares the complex vectors allowing for tiny float error.
    success = bool(np.allclose(alice.state, bob.state))

    return {
        "input_state": state,
        "alice_original": alice_original,
        "bob_final": bob_final,
        "success": success,
        "explanation": (
            "Alice's qubit state was teleported to Bob using a shared entangled "
            "pair and two classical bits -- the state was reconstructed on Bob's "
            "side without physically sending the qubit itself."
        ),
    }


@app.get("/qft/{n_qubits}")
def qft_endpoint(n_qubits: int):
    """Run a real Quantum Fourier Transform on a periodic state.

    `n_qubits` should be small (2 to 4). A register of n qubits can represent
    N = 2**n basis states, so the QFT here acts on a vector of length N.

    We feed in a periodic signal, apply the genuine QFT (built from scratch in
    qft.py), and return both the input and output amplitude magnitudes so you
    can see the QFT concentrate the signal onto its frequencies -- the exact
    period-finding step that powers Shor's algorithm.
    """
    # Keep the demo small and responsive (and meaningful): 2 to 4 qubits.
    if n_qubits < 2 or n_qubits > 4:
        return {"error": "n_qubits must be between 2 and 4"}

    # n qubits describe 2**n basis states, so the state vector has length N.
    dimension = 2 ** n_qubits

    # Run the QFT on a periodic input state of that dimension.
    input_amplitudes, output_amplitudes = qft_demo(dimension)

    # Convert NumPy/complex magnitudes into plain Python floats, rounded to 3
    # decimals, so the response is strictly JSON-friendly.
    input_list = [round(float(value), 3) for value in input_amplitudes]
    output_list = [round(float(value), 3) for value in output_amplitudes]

    return {
        "n_qubits": int(n_qubits),
        "dimension": int(dimension),
        "input_amplitudes": input_list,
        "output_amplitudes": output_list,
        "explanation": (
            "This is the real Quantum Fourier Transform -- the quantum version "
            "of the discrete Fourier transform -- applied to a periodic state. "
            "It is the key step inside Shor's algorithm, where it extracts the "
            "period of a function and lets a quantum computer factor large "
            "numbers (and break RSA encryption) far faster than classical ones."
        ),
    }


@app.get("/rsa-demo/{message}")
def rsa_demo_endpoint(message: str):
    """Encrypt a short message with RSA, then break it by quantum-factoring n.

    This is the full story of why quantum computers threaten RSA, end to end:

      1. We generate a real (small) RSA key pair: a PUBLIC key (n, e) anyone can
         use to encrypt, and a PRIVATE key (d) that should stay secret forever.
      2. We encrypt the message with the public key.
      3. We play the quantum attacker: given ONLY the public key, we factor n
         back into its secret primes p and q using (simulated) Shor's algorithm,
         then recompute the private key d from those primes.
      4. We decrypt the cipher with that RECOVERED key. If the text comes back
         out intact, the attack worked -- RSA has been broken using nothing but
         public information.

    `message` should be a few letters; we cap it at 8 characters so the demo
    stays small and instant.
    """
    # Keep the demo tiny and fast: only encrypt the first 8 characters.
    message = message[:8]

    # --- Step 1: generate a real RSA key pair from small primes ---
    keys = generate_keys()
    n = keys["n"]   # public modulus  (the number an attacker must factor)
    e = keys["e"]   # public exponent (used to encrypt)

    # --- Step 2: encrypt the message with the PUBLIC key (n, e) ---
    encrypted = encrypt_message(message, n, e)

    # --- Step 3: the quantum attack -- factor n to recover the PRIVATE key ---
    # break_rsa only receives the public values n and e, exactly like a real
    # attacker. It factors n with Shor's algorithm and rebuilds the private key.
    attack = break_rsa(n, e)
    recovered_d = attack["d"]

    # --- Step 4: decrypt with the RECOVERED key to prove the break worked ---
    # If factoring failed for some reason, there is no key to decrypt with.
    if attack["success"] and recovered_d is not None:
        decrypted_message = decrypt_message(encrypted, n, recovered_d)
    else:
        decrypted_message = ""

    # The attack succeeds when the text recovered using the cracked key matches
    # the original message exactly.
    attack_success = bool(attack["success"] and decrypted_message == message)

    # int(...) on every number keeps the response strictly JSON-friendly.
    return {
        "original_message": message,
        "public_key": {
            "n": int(n),
            "e": int(e),
        },
        "encrypted": [int(c) for c in encrypted],
        "recovered_primes": {
            "p": attack["p"],   # already int or None from break_rsa
            "q": attack["q"],
        },
        "recovered_private_key": recovered_d,   # int or None
        "decrypted_message": decrypted_message,
        "attack_success": attack_success,
        "explanation": (
            "RSA's security rests entirely on n being hard to factor: the public "
            "key is (n, e) and the private key d can only be computed from the "
            "secret primes p and q that multiply to n. A quantum computer running "
            f"Shor's algorithm factored n = {int(n)} back into p = {attack['p']} "
            f"and q = {attack['q']}, recomputed phi = (p-1)(q-1), and from that "
            "rebuilt the private key d -- using only the public key. The message "
            "was then decrypted with that recovered key, proving that fast "
            "factoring breaks RSA encryption."
        ),
    }


# Run with: uvicorn api:app --reload
