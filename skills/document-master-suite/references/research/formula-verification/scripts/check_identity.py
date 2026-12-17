#!/usr/bin/env python3
"""Check whether two expressions are equal, symbolically and numerically.

Usage:
    uv run --with sympy python check_identity.py "LHS" "RHS" [options]

Examples:
    check_identity.py "sin(x)**2 + cos(x)**2" "1"
    check_identity.py "sqrt(x**2)" "x" --positive
    check_identity.py "(1+r/n)**(n*t)" "exp(r*t)" --samples 5     # expected: not equal

Expressions use SymPy syntax: `**` for powers, `exp`, `log` (natural), `sqrt`, `pi`, `E`.
Every free symbol is sampled at random from [--low, --high]. The default range is
positive, which avoids branch cuts of sqrt/log; widen it with --low -10 if the identity
must hold for negative values too.

Exit codes: 0 = equal (symbolic proof or every numeric sample agrees),
            1 = not equal (numeric counterexample printed),
            2 = input error or inconclusive (all samples failed to evaluate).

parse_expr evaluates Python; only pass expressions you wrote or have read.
"""
import argparse
import random
import sys

try:
    import sympy as sp
    from sympy.parsing.sympy_parser import (convert_xor, parse_expr,
                                            standard_transformations)
except ImportError:
    sys.exit("sympy is not installed: run with `uv run --with sympy python check_identity.py ...`")


def parse(text, assumptions):
    expr = parse_expr(text, transformations=standard_transformations + (convert_xor,))
    if not assumptions:
        return expr
    return expr.subs({s: sp.Symbol(s.name, **assumptions) for s in expr.free_symbols})


def symbolic_zero(diff):
    for fn in (sp.simplify, lambda e: sp.simplify(sp.expand(e)), sp.trigsimp, sp.powsimp):
        try:
            if fn(diff) == 0:
                return True
        except Exception:  # some simplifiers fail on exotic input; try the next one
            continue
    return False


def numeric_check(lhs, rhs, symbols, samples, low, high, rtol, seed):
    rng = random.Random(seed)
    passed, failures, skipped = 0, [], 0
    for _ in range(samples):
        point = {s: sp.Float(rng.uniform(low, high), 30) for s in symbols}
        try:
            a = complex(lhs.subs(point).evalf(30))
            b = complex(rhs.subs(point).evalf(30))
        except (TypeError, ValueError, ZeroDivisionError):
            skipped += 1
            continue
        if a != a or b != b:  # NaN
            skipped += 1
            continue
        scale = max(abs(a), abs(b), 1e-300)
        if abs(a - b) <= rtol * scale or abs(a - b) <= 1e-25:
            passed += 1
        else:
            failures.append((point, a, b))
    return passed, failures, skipped


def fmt(z):
    return f"{z.real:.12g}" if abs(z.imag) < 1e-20 else f"{z.real:.12g}{z.imag:+.12g}j"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("lhs")
    ap.add_argument("rhs")
    ap.add_argument("--positive", action="store_true", help="declare all symbols positive")
    ap.add_argument("--real", action="store_true", help="declare all symbols real")
    ap.add_argument("--samples", type=int, default=20, help="random points (default 20)")
    ap.add_argument("--low", type=float, default=0.1, help="sample range low (default 0.1)")
    ap.add_argument("--high", type=float, default=10.0, help="sample range high (default 10)")
    ap.add_argument("--rtol", type=float, default=1e-9, help="relative tolerance (default 1e-9)")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args()

    assumptions = {}
    if args.positive:
        assumptions["positive"] = True
    elif args.real:
        assumptions["real"] = True

    try:
        lhs, rhs = parse(args.lhs, assumptions), parse(args.rhs, assumptions)
    except Exception as exc:
        print(f"ERROR: could not parse input: {exc}")
        return 2

    symbols = sorted(lhs.free_symbols | rhs.free_symbols, key=lambda s: s.name)
    print(f"LHS: {lhs}\nRHS: {rhs}\nSymbols: {', '.join(map(str, symbols)) or '(none)'}")

    proved = symbolic_zero(lhs - rhs)
    print(f"Symbolic: {'simplify(lhs - rhs) == 0' if proved else 'not proven (does not mean false)'}")

    passed, failures, skipped = numeric_check(lhs, rhs, symbols, args.samples,
                                              args.low, args.high, args.rtol, args.seed)
    print(f"Numeric: {passed} agree, {len(failures)} disagree, {skipped} not evaluable "
          f"(range [{args.low}, {args.high}], rtol {args.rtol})")

    if failures:
        point, a, b = failures[0]
        where = ", ".join(f"{s}={float(v):.6g}" for s, v in point.items())
        print(f"Counterexample: {where}\n  lhs = {fmt(a)}\n  rhs = {fmt(b)}")
        print("RESULT: NOT EQUAL")
        return 1
    if proved or passed > 0:
        print("RESULT: EQUAL" + ("" if proved else " (numerically only; not a proof)"))
        return 0
    print("RESULT: INCONCLUSIVE (no sample could be evaluated)")
    return 2


if __name__ == "__main__":
    sys.exit(main())
