def solve_mod(A, b, p):
    """All equations must agree and the solution must be unique."""
    n = len(A[0]); M = [r[:] + [v] for r, v in zip(A, b)]; rank = 0
    for c in range(n):
        piv = next((i for i in range(rank, len(M)) if M[i][c] % p), None)
        assert piv is not None, "underdetermined"
        M[rank], M[piv] = M[piv], M[rank]
        inv = pow(M[rank][c], -1, p)
        M[rank] = [x * inv % p for x in M[rank]]
        for i in range(len(M)):
            if i != rank and M[i][c]:
                M[i] = [(x - M[i][c] * y) % p for x, y in zip(M[i], M[rank])]
        rank += 1
    assert all(r[n] % p == 0 for r in M[rank:]), "inconsistent"
    return [M[i][n] for i in range(n)]

