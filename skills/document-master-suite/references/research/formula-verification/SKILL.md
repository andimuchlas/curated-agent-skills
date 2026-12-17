---
name: formula-verification
description: Verifies equations and derivations before they go into a paper or report, using dimensional analysis (by hand and with pint), symbolic checks with SymPy, random numerical spot checks, limiting and special cases, comparison against a published result by equation number, a notation table, and rules for presenting a verified derivation. Use when asked to check this formula or derivation, verify an equation from a paper, derive a result, confirm units, or before publishing any document that contains math.
---

# Formula Verification

## Contents
- Overview
- When to Use
- Workflow
- 1. Dimensional Analysis
- 2. Symbolic Verification (SymPy)
- 3. Numerical Spot Checks
- 4. Limiting and Special Cases
- 5. Compare Against the Published Result
- 6. Notation Consistency
- 7. Reporting a Verified Derivation
- Checklist
- Pitfalls

## Overview

An equation in a document is a claim. It is verified when it passes independent checks that could have failed: units balance, the algebra reduces to zero, random numbers agree, and known special cases come out right. No single check is enough. SymPy can prove an identity but cannot tell you the model is the right one; a dimensional check catches a missing factor of $g$ but not a missing factor of 2. Layout and symbol conventions follow [plain-style](../../foundations/plain-style/SKILL.md) (Equations section); citing the source of an equation follows [source-validation](../../foundations/source-validation/SKILL.md).

Run every snippet: `uv run --with sympy --with pint python check.py`. Keep the verification script with the project (supplementary material or appendix), not in your head.

## When to Use

- A derivation, closed-form result, or model equation is about to appear in a paper, thesis chapter, or report.
- An equation is copied from a paper or textbook and you need to confirm it and its conditions.
- A reviewer or user asks "is this formula right?" or a computed number looks wrong.

## Workflow

```
1. Write down every symbol with meaning and unit (notation table, section 6)
2. Dimensional check of each equation, by hand, then pint for anything non-trivial
3. Symbolic check of each derivation step (SymPy), not only the final line
4. Numerical spot check at random points; independent numerical method if possible
5. Limiting/special cases that must hold
6. Compare with the published result (equation number, conditions, notation map)
7. Record what was checked; present the derivation (section 7)
```

Any failure stops the line: find the faulty step before going on.

## 1. Dimensional Analysis

By hand: replace each symbol by its dimension ($M$, $L$, $T$, $\Theta$, $I$, $N$) and reduce. Both sides of an equation, and every term in a sum, must match. Arguments of $\exp$, $\log$, $\sin$ must be dimensionless. Example, drag force $F = \tfrac12 \rho C_d A v^2$: $(M L^{-3})(1)(L^2)(L^2 T^{-2}) = M L T^{-2}$, a force.

With pint, evaluate the formula on unit-carrying inputs and assert the result's dimension:

```python
import pint
ureg = pint.UnitRegistry(); Q = ureg.Quantity

def drag_force(rho, Cd, A, v):
    return 0.5 * rho * Cd * A * v**2

F = drag_force(Q(1.2, "kg/m^3"), 0.47, Q(0.01, "m^2"), Q(20, "m/s"))
assert F.check("[force]"), F.dimensionality
print(F.to("N"))                       # 1.128 newton
Q(1, "m") + Q(1, "s")                  # raises pint.DimensionalityError
```

## 2. Symbolic Verification (SymPy)

Declare assumptions (`positive=True`, `real=True`) that match the physics; without them `sqrt(x**2)` does not simplify to `x`. Check **each step**, so a failure points at the faulty line.

```python
import sympy as sp
v, g, t, theta = sp.symbols("v g t theta", positive=True)

y = v*sp.sin(theta)*t - g*t**2/2                       # step 1: height
t_f = [r for r in sp.solve(sp.Eq(y, 0), t) if r != 0][0]
assert sp.simplify(t_f - 2*v*sp.sin(theta)/g) == 0     # step 2: flight time
R_claim = v**2*sp.sin(2*theta)/g                       # step 3: claimed range
assert sp.simplify(v*sp.cos(theta)*t_f - R_claim) == 0
assert sp.simplify(sp.diff(R_claim, theta).subs(theta, sp.pi/4)) == 0  # optimum at 45 deg
```

Other checks that work the same way:

```python
x, a, m, k, A = sp.symbols("x a m k A", positive=True)
F = -(a*x + 1)*sp.exp(-a*x)/a**2                       # claimed antiderivative
assert sp.simplify(sp.diff(F, x) - x*sp.exp(-a*x)) == 0             # differentiate back
assert sp.simplify(sp.integrate(x*sp.exp(-a*x), (x, 0, sp.oo)) - 1/a**2) == 0
xt = A*sp.cos(sp.sqrt(k/m)*t)                          # claimed ODE solution
assert sp.simplify(m*sp.diff(xt, t, 2) + k*xt) == 0    # substitute into m x'' + k x = 0
```

`simplify(lhs - rhs) == 0` is a proof. A non-zero or unsimplified result is **not** a disproof: try `expand`, `trigsimp`, `powsimp`, or `factor`, check assumptions, then go to numerical checks. For a quick one-off comparison use the bundled script:

```bash
uv run --with sympy python scripts/check_identity.py "sin(x)**2 + cos(x)**2" "1"
uv run --with sympy python scripts/check_identity.py "sqrt(x**2)" "x" --low -10   # counterexample
uv run --with sympy python scripts/check_identity.py "log(a*b)" "log(a)+log(b)" --positive
```

It prints the symbolic result, numeric agreement at random points, and a counterexample if one exists. Exit code 0 = equal, 1 = not equal, 2 = inconclusive or parse error.

## 3. Numerical Spot Checks

Evaluate both forms at many random points, over the full domain the result claims (include negative values, small and large magnitudes if allowed). Then, where possible, compare with an **independent** method: numerical integration, a finite-difference derivative, or a direct simulation.

```python
import math, random
f = sp.lambdify((v, g, theta), R_claim, "math")
rng = random.Random(42)
for _ in range(1000):
    p = (rng.uniform(0.1, 100), rng.uniform(1, 20), rng.uniform(0.01, math.pi/2))
    assert math.isclose(f(*p), 2*p[0]**2*math.sin(p[2])*math.cos(p[2])/p[1], rel_tol=1e-12)

def simulate_range(v0, g0, th, dt=1e-5):                # independent: time stepping
    x = y = 0.0; vx, vy = v0*math.cos(th), v0*math.sin(th)
    while True:
        x, y, vy = x + vx*dt, y + vy*dt - 0.5*g0*dt**2, vy - g0*dt
        if y < 0:
            return x
print(simulate_range(20, 9.81, 0.6), f(20, 9.81, 0.6))   # 38.0037 vs 38.0036
```

Use a relative tolerance suited to the arithmetic (1e-9 to 1e-12 for closed forms, looser for simulations, with the expected discretization error stated).

## 4. Limiting and Special Cases

List the cases the formula must reproduce before checking: a parameter at zero or infinity, a symmetric configuration, a known simpler model it should reduce to, conservation laws, signs and monotonicity.

```python
m, c, v = sp.symbols("m c v", positive=True)
K = (1/sp.sqrt(1 - v**2/c**2) - 1)*m*c**2                # relativistic kinetic energy
lead = sp.series(K, v, 0, 4).removeO()
assert sp.simplify(lead - m*v**2/2) == 0                 # reduces to Newtonian at v << c
beta = sp.symbols("beta")                                # no assumptions: see Pitfalls
print(sp.limit(1/sp.sqrt(1 - beta**2) - 1, beta, 1, dir="-"))            # oo
print([sp.N(K.subs({m: 1, c: 1, v: 1 - 10**-k})) for k in (2, 4, 6)])   # grows
```

## 5. Compare Against the Published Result

1. Retrieve the source and verify it per [source-validation](../../foundations/source-validation/SKILL.md). Record the exact location: "Eq. (12), p. 7".
2. Write a notation map from their symbols to yours (their $\kappa$ = your $k/m$; their time in ms).
3. Copy their equation **with its stated conditions** (small-angle, steady state, isotropic material, $Re < 2000$). A formula used outside its conditions is wrong even if typed correctly.
4. Check your version equals theirs under the map with SymPy or `check_identity.py`.
5. If they disagree, recheck your derivation first, then look for an erratum or a later paper that reproduces the result. Published equations do contain typos. If you conclude the source is wrong, say so explicitly with your derivation; do not silently "fix" it.
6. If you use their equation without re-deriving it, attribute it with the equation number: "following Eq. (12) of [ref]".

## 6. Notation Consistency

Keep one table for the document and check every equation and every prose mention against it:

| Symbol | Meaning | Unit | First defined | Source symbol |
| :--- | :--- | :--- | :--- | :--- |
| $v$ | launch speed | m s⁻¹ | Eq. (1) | $u$ in [ref], Eq. (3) |
| $\theta$ | launch angle from horizontal | rad | Eq. (1) | same |
| $g$ | gravitational acceleration | m s⁻² | Eq. (1) | same |
| $R$ | horizontal range | m | Eq. (4) | $L$ |

Rules: one symbol per quantity, one quantity per symbol; subscripts consistent ($t_f$ everywhere, not $t_f$ then $T_\text{flight}$); vectors in one style; angles in radians in code. Grep the source (`grep -n '\\theta' paper.tex`) to catch drift.

## 7. Reporting a Verified Derivation

- **Main text:** the result, the assumptions it rests on, and the two or three steps a reader needs to follow the logic. Number equations you refer to. Define every symbol at first use with units.
- **Appendix:** the full derivation, step by step, each line following from the previous one by a stated operation ("substituting (3) into (2)", "integrating by parts").
- **Supplementary material or repository:** the verification script, with the SymPy/pint versions.
- **Methods sentence (when useful):** "All derivations were checked symbolically with SymPy 1.14 and numerically at 1,000 random parameter values; the script is in Supplementary File S1." State only what you ran.
- For Indonesian documents: "Seluruh penurunan rumus diperiksa secara simbolik dengan SymPy dan secara numerik ...", same content, formal register.

## Checklist

- [ ] Every symbol in the notation table, with unit; no symbol reused
- [ ] Every equation and every summed term dimensionally consistent; transcendental arguments dimensionless
- [ ] Each derivation step checked symbolically (or numerically with stated tolerance)
- [ ] Random-point check over the full claimed domain; independent numerical method where feasible
- [ ] Limiting/special cases listed in advance and passed
- [ ] Published equations matched by number, conditions stated, notation mapped
- [ ] Verification script saved with the project and referenced
- [ ] Final typeset equation re-checked against the verified expression (typesetting introduces errors too)

## Pitfalls

| Pitfall | Fix |
| :--- | :--- |
| Checking only the final result | Check each step; a correct-looking end can hide two cancelling errors |
| `simplify` returns non-zero, so "the formula is wrong" | Not a disproof; try other simplifiers, assumptions, then numerics |
| Missing assumptions (`sqrt(x**2) != x`) | Declare `positive`/`real` as the physics requires; test negative values if the domain includes them |
| Trusting one CAS result. SymPy 1.14.0 returns `-oo` for `limit(1/sqrt(1 - b**2), b, 1, "-")` when `b` is declared positive, `oo` without the assumption | Confirm limits and integrals numerically near the point |
| Sampling only a convenient range | Sample the whole claimed domain, including edge regions |
| Symbol names clash with SymPy constants (`E`, `I`, `N`, `S`, `O`, `Q`) | Rename (`E_k`, `I_0`) or create symbols with `sp.Symbol("E")` instead of parsing strings |
| Degrees vs radians, `log` vs `log10` | Radians and natural log in code; convert at input and output |
| Multiplying temperatures in °C | Convert to kelvin first; pint raises `OffsetUnitCalculusError` |
| Published equation used outside its stated conditions | Copy the conditions with the equation and check them for your case |
| Retyping the verified result into LaTeX by hand | Generate with `sp.latex(expr)` or re-check the typeset version |
