"""
Maximum search on an array of exam scores: iterative vs. recursive.

Both functions return the largest value in `scores`.

The recursive version shrinks the problem by one element per call
(linear recursion, n-1). It uses an index instead of list slicing so each
call does O(1) work; slicing (scores[1:]) would copy the list every call
and turn the algorithm into O(n^2).
"""


def max_iterative(scores):
    """
    Compare every element with the running maximum.

    Comparisons : n - 1            -> time  O(n)
    Extra space : one variable     -> space O(1)
    """
    if not scores:
        raise ValueError("array is empty")
    current_max = scores[0]
    for i in range(1, len(scores)):
        if scores[i] > current_max:
            current_max = scores[i]
    return current_max


def max_recursive(scores, n=None):
    """
    max(A[0..n-1]) = A[0]                              if n == 1   (base case)
                   = larger of A[n-1] and max(A[0..n-2]) otherwise

    Recurrence  : T(n) = T(n-1) + 1, T(1) = 0  ->  T(n) = n - 1  -> time  O(n)
    Call depth  : n stack frames                                 -> space O(n)
    """
    if n is None:
        if not scores:
            raise ValueError("array is empty")
        n = len(scores)
    if n == 1:
        return scores[0]
    rest_max = max_recursive(scores, n - 1)
    return scores[n - 1] if scores[n - 1] > rest_max else rest_max
