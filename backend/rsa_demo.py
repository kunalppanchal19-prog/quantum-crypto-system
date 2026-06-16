# rsa_demo.py
# A tiny but REAL RSA implementation, written from scratch for teaching.
#
# RSA is the encryption that secures much of the internet. Its security rests on
# ONE hard problem: given a big number n that is the product of two secret primes
# p and q, nobody can factor n back into p and q in reasonable time -- on a
# classical computer. A quantum computer running Shor's algorithm CAN factor n
# quickly, and once you know p and q the whole private key falls out. This file
# lets you watch that happen end to end with small numbers.
#
# We deliberately use SMALL primes (so n is only a few digits). That keeps the
# math easy to follow and makes the "quantum" factoring instant. Real RSA uses
# primes hundreds of digits long -- the math below is identical, just bigger.

from math import gcd          # greatest common divisor, used to check coprimality

# Import the (simulated) Shor's-algorithm factoring we already built. This is the
# "quantum attacker": it takes the public number n and recovers its two primes.
from shor import shor_factor


def _modular_inverse(e, phi):
    """Return d such that (e * d) mod phi == 1 (the modular inverse of e).

    This is the heart of making an RSA private key. We use the Extended
    Euclidean Algorithm, which finds integers x, y with e*x + phi*y = gcd(e, phi).
    When gcd(e, phi) == 1 (which RSA requires), that x is exactly the inverse we
    need, reduced into the range 0 .. phi-1.
    """
    # Standard extended Euclidean algorithm tracking the coefficient of e.
    old_r, r = e, phi
    old_s, s = 1, 0
    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s

    # old_s is the coefficient x; make sure it is a positive residue mod phi.
    return old_s % phi


def generate_keys():
    """Build a real RSA key pair from two small primes and return both keys.

    Returns a dictionary with the public key (n, e), the private key (d), and the
    secret primes (p, q) so the demo can show every step. In real RSA p and q are
    destroyed after key generation -- here we keep them only to explain the math.
    """
    # Step 1: pick two small primes. Their product n = 3233 is bigger than any
    # ASCII character code (max 127), which guarantees each character encrypts to
    # a unique value that can be decrypted back exactly.
    p = 61
    q = 53

    # Step 2: n is the "modulus" -- the public number everyone can see. Its
    # security is that factoring it back into p and q is supposed to be hard.
    n = p * q                      # 61 * 53 = 3233

    # Step 3: Euler's totient phi counts the integers below n that are coprime to
    # it. For a product of two primes this is simply (p-1)*(q-1). phi is SECRET --
    # knowing it is equivalent to knowing the private key.
    phi = (p - 1) * (q - 1)        # 60 * 52 = 3120

    # Step 4: pick the public exponent e. It must be coprime to phi (share no
    # factors) so that a matching private exponent exists. 17 is a small, valid,
    # classic choice for these primes.
    e = 17
    # Safety check: confirm e really is coprime to phi before trusting it.
    if gcd(e, phi) != 1:
        raise ValueError("Chosen e is not coprime to phi; pick a different e")

    # Step 5: the private exponent d is the modular inverse of e mod phi, i.e.
    # the number with (e * d) mod phi == 1. This is the secret that undoes
    # encryption. Anyone who can compute phi (by factoring n) can compute d.
    d = _modular_inverse(e, phi)   # = 2753 for these values

    return {
        "p": p,
        "q": q,
        "n": n,
        "phi": phi,
        "e": e,
        "d": d,
    }


def encrypt_message(message, n, e):
    """Encrypt a short text string with the PUBLIC key (n, e).

    RSA encrypts numbers, so we turn each character into its character code, then
    raise it to the power e modulo n:  cipher = (char_code ** e) mod n.
    We encrypt one character at a time (simple "textbook" RSA) and return the
    list of cipher numbers. pow(base, exp, mod) does the modular exponentiation
    efficiently without ever building the gigantic intermediate value.
    """
    cipher_list = []
    for character in message:
        char_code = ord(character)             # character -> its numeric code
        cipher_number = pow(char_code, e, n)   # (char_code ** e) mod n
        cipher_list.append(cipher_number)
    return cipher_list


def decrypt_message(cipher_list, n, d):
    """Decrypt a list of cipher numbers with the PRIVATE key (n, d).

    Decryption mirrors encryption using the private exponent d:
        char_code = (cipher ** d) mod n.
    The RSA math guarantees this returns the ORIGINAL char_code, because e and d
    are inverses mod phi. We then map each code back to its character and join
    them into the recovered text.
    """
    characters = []
    for cipher_number in cipher_list:
        char_code = pow(cipher_number, d, n)   # (cipher ** d) mod n
        characters.append(chr(char_code))      # numeric code -> character
    return "".join(characters)


def break_rsa(n, e):
    """Recover the PRIVATE key from only the PUBLIC key -- the quantum attack.

    A real attacker only ever sees n and e. The private exponent d stays secret
    because computing it needs phi = (p-1)*(q-1), and phi needs the secret primes
    p and q. The single thing standing between the attacker and the private key
    is factoring n -- exactly the problem Shor's algorithm solves on a quantum
    computer. So here we:
        1. Factor n back into p and q (the quantum / Shor step).
        2. Recompute phi the same way the key generator did.
        3. Recompute d as the modular inverse of e mod phi.
    The result is the very same private key, reconstructed from public data.
    """
    # Step 1: hand n to our (simulated) Shor's algorithm to recover the primes.
    factor_result = shor_factor(n)
    p = factor_result["factor1"]
    q = factor_result["factor2"]

    # If factoring failed (e.g. n was prime), we cannot rebuild the key.
    if not factor_result["success"] or p is None or q is None:
        return {
            "p": None,
            "q": None,
            "phi": None,
            "d": None,
            "success": False,
        }

    # Step 2: rebuild phi exactly as generate_keys() did -- this is why knowing
    # p and q is game over for RSA security.
    phi = (p - 1) * (q - 1)

    # Step 3: rebuild the private exponent d from e and the recovered phi.
    d = _modular_inverse(e, phi)

    return {
        "p": int(p),
        "q": int(q),
        "phi": int(phi),
        "d": int(d),
        "success": True,
    }


# Quick self-test when run directly: python rsa_demo.py
if __name__ == "__main__":
    keys = generate_keys()
    print("Public key (n, e):", keys["n"], keys["e"])
    print("Private key d:", keys["d"])

    secret = "Hi"
    cipher = encrypt_message(secret, keys["n"], keys["e"])
    print("Encrypted:", cipher)

    # Attacker recovers the private key from the public key alone.
    broken = break_rsa(keys["n"], keys["e"])
    print("Recovered primes:", broken["p"], broken["q"], "-> d =", broken["d"])

    cracked = decrypt_message(cipher, keys["n"], broken["d"])
    print("Decrypted with recovered key:", cracked)
    print("Attack success:", cracked == secret)
