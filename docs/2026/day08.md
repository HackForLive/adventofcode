# Day 8: Random Seed Sequence

## Problem

A sequence starts with a seed string of length $b$. It then grows in blocks:
block $d$ has $d$ characters, copied from earlier in the sequence in reverse and shifting by one each time. 
We are asked to find a sequence on start index and of given length.


Example with the seed `abcde`, one block per step:

```text
step 0:  abcde
step 1:  abcdea
step 2:  abcdeacb
step 3:  abcdeacbedc
step 4:  abcdeacbedccaed
```

The final sequence, split into blocks:

```text
abcde | a   | cb  | edc | caed
seed    d=1   d=2   d=3   d=4
```

## First idea: Build the sequence

It works for the first part but obviously it has memory constraints for the second part where we need to store
 about $10^{14}$ characters of memory, so that is not an option.

## Key observation

With 0-based indexing, block $d$ is the reverse of positions $d-1$ to $2d-2$.
So we never need the sequence itself. Any index can be mapped to a much
smaller one, again and again, until it lands inside the seed.

For an index $i \ge b$:

1. Let $m = i - b + 1$, the position counted from the end of the seed.
2. Find the block: the smallest $d$ with $\frac{d(d+1)}{2} \ge m$.
3. Find the position in the block: $s = m - \frac{d(d-1)}{2}$, where $1 \le s \le d$.
4. Jump to index $2d - 1 - s$.

For example, looking up index 13 with the seed `abcde` ($b = 5$):

```text
index 13  →  block d=4, position s=3  →  jump to 2·4-1-3 = 4
index  4  →  inside the seed          →  'e'
```

## Code

```python
def get_idx(number: int, base_len: int) -> int:
    if number < base_len:
        return number
    # position counted from the end of the seed
    m = number - base_len + 1
    # float version, off by one for huge numbers:
    # d = math.ceil((-1 + sqrt(1 + 8*(number-base_len+1))) / 2)
    # quadratic formula, integers only
    d = (math.isqrt(8*m - 7) + 1) // 2
    # index based
    s = m - (d*(d-1))//2

    return get_idx(number=d-1 + (d-s), base_len=base_len)
```

## Why it is fast

We find a new index of approximately $\sqrt{n}$ (times a constant) in $O(1)$ time and memory. If we repeat it
until we reach the start sequence we get

1. $\sqrt{n} = n^{1/2}$
2. $\sqrt{\sqrt{n}} = n^{1/4}$
3. $\sqrt{\sqrt{\sqrt{n}}} = n^{1/8}$

After $k$ jumps the index is about $n^{1/2^k}$. We are done when it is a small constant:

$$
n^{1/2^k} \le 2
\;\Rightarrow\; \frac{\log_2 n}{2^k} \le 1
\;\Rightarrow\; k \ge \log_2 \log_2 n
$$

So one character costs $O(\log \log n)$ time.

## Caveat: computing the block number

With $m = i - b + 1$, there are two ways to get the block $d$.

**Float:** the smallest $d$ with $\frac{d(d+1)}{2} \ge m$, so solve and round up.

```python
d = math.ceil((-1 + math.sqrt(1 + 8*m)) / 2)
```

**Integer:** the largest $d$ whose earlier blocks do not reach $m$, so solve and round down.

```python
d = (math.isqrt(8*m - 7) + 1) // 2
```

Derivation:

$$
\begin{aligned}
\frac{d(d-1)}{2} &< m \\
d(d-1) &\le 2m - 2 && \text{(integers)} \\
4d^2 - 4d + 1 &\le 8m - 7 && (\times 4,\ +1) \\
(2d-1)^2 &\le 8m - 7 \\
d &\le \frac{\sqrt{8m-7} + 1}{2}
\end{aligned}
$$

Floats hold every integer exactly only up to $2^{53} \approx 9 \cdot 10^{15}$, so
the float version can be off by one for huge $m$ (it is at $m \approx 5 \cdot 10^{17}$).
`math.isqrt` is exact for any size. Inputs around $10^{14}$ work with both.
