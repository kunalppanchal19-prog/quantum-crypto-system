# shor.py
# A simulation of Shor's Algorithm, the quantum algorithm that can factor a
# number N into its prime factors. Because RSA encryption relies on factoring
# being hard, this algorithm is what would "break" RSA on a real quantum
# computer.
#
# HONESTY NOTE (important):
#   The hardest step of Shor's algorithm is "period finding". On REAL quantum
#   hardware that step uses the Quantum Fourier Transform (QFT) to find the
#   period exponentially faster than any classical computer. Here we do NOT
#   have a quantum computer, so we SIMULATE the period-finding classically:
#     * for small numbers we run the genuine Shor steps (random base -> period
#       -> gcd) so you can see the real algorithm work, and
#     * for bigger numbers we fall back to an efficient classical factoring
#       engine (Pollard's rho) so the demo stays fast and never hangs.
#   In both cases the math is classical -- only a real quantum chip would get
#   the famous exponential speedup.

import random            # picking random bases for the Shor / Pollard steps
from math import gcd     # gcd = greatest common divisor (a classic math tool)

# --- Effort caps so the demo NEVER hangs --------------------------------
# A single period search walks a^1, a^2, a^3, ... mod N. The real period is
# always smaller than N, but for 6-7 digit numbers that could be a million
# steps, so we cap it. If we blow the cap we simply try a different base or
# fall back to the efficient engine below.
MAX_PERIOD_STEPS = 200_000   # max multiplications in one period search
SHOR_ATTEMPTS = 25           # how many random bases the "quantum" path tries


def is_prime(n):
    """Return True if n is prime, using the Miller-Rabin primality test.

    Trial division would be slow for 7-digit numbers; Miller-Rabin answers in a
    handful of steps. With this fixed set of "witness" bases the test is
    deterministic (always correct) for every n below 3.3 * 10^24, which easily
    covers anything a user can type here.
    """
    if n < 2:
        return False

    # Quick check against the small primes (also handles n being one of them).
    small_primes = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
    for p in small_primes:
        if n % p == 0:
            return n == p

    # Write n - 1 as d * 2^s with d odd (the form Miller-Rabin needs).
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    # Each witness either proves n is composite or "passes". If every witness
    # passes, n is prime (guaranteed for n < 3.3e24 with these bases).
    for a in small_primes:
        x = pow(a, d, n)            # a^d mod n via fast modular exponentiation
        if x == 1 or x == n - 1:
            continue               # this witness passes
        for _ in range(s - 1):
            x = (x * x) % n        # square our way up to a^(n-1)
            if x == n - 1:
                break
        else:
            return False           # no square hit n-1 -> n is composite
    return True


def find_period(a, N):
    """Find the period r: the smallest r >= 1 where (a^r) mod N == 1.

    The "period" is the length of the repeating cycle you get when you keep
    multiplying by a (mod N). On real hardware the QFT finds this instantly;
    here we walk the cycle by hand, but cap the work at MAX_PERIOD_STEPS so a
    large number can never make us loop for ages. Returns None if no period is
    found within the cap.
    """
    value = a % N   # value starts as a^1 mod N
    r = 1           # r counts which power we are currently on

    # Keep multiplying by a (mod N) until we cycle back to 1.
    while value != 1:
        value = (value * a) % N   # move from a^r to a^(r+1), all mod N
        r += 1                    # we are now looking at one higher power

        # Stop if we exceed our effort cap -- keeps the demo responsive.
        if r > MAX_PERIOD_STEPS:
            return None

    return r   # the smallest r with a^r mod N == 1


def _shor_period_finding(N):
    """Try to find a non-trivial factor of N via genuine Shor-style steps.

    This is the educational "quantum" path: pick a random base a, find its
    period r, and pull a factor out of gcd(a^(r/2) +/- 1, N). It works well for
    the classic small demos. Returns a factor, or None if the capped attempts
    don't pan out (the caller then uses the efficient fallback).
    """
    for _ in range(SHOR_ATTEMPTS):
        # Step 1: pick a random base a in 2 .. N-1.
        a = random.randrange(2, N)

        # Step 2: maybe we get lucky and a already shares a factor with N.
        d = gcd(a, N)
        if d > 1:
            return d   # gcd > 1 means d divides N -- a free factor

        # Step 3: find the period r of a modulo N (the step a QFT accelerates).
        r = find_period(a, N)

        # We need a period that exists and is EVEN for the next step to work.
        if r is None or r % 2 != 0:
            continue

        # Step 4: x = a^(r/2) mod N. If x == N-1 we only get trivial factors.
        x = pow(a, r // 2, N)
        if x == N - 1:
            continue

        # Step 5: the real factors hide inside gcd(x-1, N) and gcd(x+1, N).
        for candidate in (gcd(x - 1, N), gcd(x + 1, N)):
            if 1 < candidate < N:
                return candidate

    return None   # capped attempts exhausted -- let the fast engine take over


def _pollard_rho(N):
    """Efficiently find a non-trivial factor of composite N (Pollard's rho).

    This is a classical algorithm that finds a factor of a 6-7 digit semi-prime
    almost instantly, so the demo stays fast where the step-by-step period
    search would be too slow. It is NOT quantum -- it is the honest, efficient
    stand-in for the period-finding speedup a real quantum computer would give.
    """
    if N % 2 == 0:
        return 2

    # Restart with fresh random parameters if a run collapses (d == N).
    while True:
        x = random.randrange(2, N)
        y = x
        c = random.randrange(1, N)
        d = 1
        # "Tortoise and hare": x steps once, y steps twice; gcd of their gap
        # with N reveals a factor once the sequences fall into a cycle.
        while d == 1:
            x = (x * x + c) % N
            y = (y * y + c) % N
            y = (y * y + c) % N
            d = gcd(abs(x - y), N)
        if d != N:
            return d   # found a proper factor


def shor_factor(N):
    """Factor N using Shor's-algorithm logic, returning a result dictionary.

    The dictionary always contains:
        number   -- the input N
        factor1  -- the smaller factor (or None)
        factor2  -- the larger factor  (or None)
        is_prime -- True if N is prime (and so has no two smaller factors)
        success  -- True if we returned two real factors
        message  -- a short human-readable explanation

    Handles even numbers, primes, and composites up to ~7 digits without ever
    hanging, thanks to the effort caps and the efficient Pollard fallback.
    """
    # Guard against numbers too small to factor into two parts.
    if N < 2:
        return {
            "number": int(N),
            "factor1": None,
            "factor2": None,
            "is_prime": False,
            "success": False,
            "message": f"{N} is too small to factor into two primes",
        }

    # Easy case: any even number has 2 as a factor right away.
    if N % 2 == 0:
        return {
            "number": int(N),
            "factor1": 2,
            "factor2": int(N // 2),
            "is_prime": (N == 2),
            "success": (N != 2),   # 2 itself is prime, not a product of two
            "message": (
                "2 is prime and cannot be split further"
                if N == 2 else f"{N} is even, so 2 is an immediate factor"
            ),
        }

    # Prime numbers cannot be written as a product of two SMALLER primes.
    if is_prime(N):
        return {
            "number": int(N),
            "factor1": None,
            "factor2": None,
            "is_prime": True,
            "success": False,
            "message": f"{N} is prime, so it has no two smaller prime factors",
        }

    # Composite odd number: first try the genuine Shor period-finding path
    # (great for the small classic demos), then fall back to the fast engine.
    factor = _shor_period_finding(N)
    if factor is None:
        factor = _pollard_rho(N)

    # Order the two factors so the smaller one is reported first.
    factor1, factor2 = sorted((int(factor), int(N // factor)))
    return {
        "number": int(N),
        "factor1": factor1,
        "factor2": factor2,
        "is_prime": False,
        "success": True,
        "message": f"{N} = {factor1} x {factor2}",
    }


# This block only runs when you run the file directly (python shor.py).
if __name__ == "__main__":
    # A small helper that factors one number and prints a clear message.
    def break_number(N):
        print(f"Breaking N={N} ...")
        result = shor_factor(N)
        if result["success"]:
            print(f"  Found secret primes: {result['factor1']} and {result['factor2']}")
        else:
            print(f"  {result['message']}")
        print()  # blank line to separate each example

    # Classic tiny RSA-style examples plus some bigger semi-primes.
    # (17 is prime and 999919 = 991 x 1009 shows a near-a-million semi-prime.)
    for demo in (15, 21, 35, 143, 323, 9991, 99973, 999919, 17):
        break_number(demo)
