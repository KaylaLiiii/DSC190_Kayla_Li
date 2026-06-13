# Halving Theorem for Version Spaces

**Kayla Li — DSC190 Final Project**

This repository contains a Lean formalization artifact for a DSC190 final
project on the halving argument for finite version-space learners.

## Main Theorem

The Lean file is `VersionSpaceHalving.lean`, in namespace `VersionSpaceHalving`.
The main result is:

```lean
mistake_halves_version_space
```

It states that after a mistaken majority prediction, the updated version space
has size at most half of the original version space.

## Mathematical Meaning

Patterns are represented as functions `Fin n -> Bool`, assigning a Boolean
label to each of `n` indices. A version space is a finite set of such patterns.

For an index `j`, the version space is split into patterns that predict `true`
and patterns that predict `false`. The learner predicts by majority: it chooses
the label supported by at least as many remaining patterns. If that prediction
is wrong, then the true label must correspond to the smaller side of the split.

## What Is Proved

The formal theorem proves the one-step halving property:

```lean
2 * (update S j y).card <= S.card
```

under the assumption:

```lean
majorityPrediction S j ≠ y
```

Here `update S j y` filters the version space to keep only patterns consistent
with the observed true label `y` at index `j`.

## What Is Assumed / Imported

The file imports:

```lean
import Mathlib.Data.Finset.Card
import Mathlib.Tactic
```

The proof uses finite sets, cardinalities, Boolean case analysis, and arithmetic
reasoning via Mathlib tactics. It does not introduce new axioms.

## How to Check the File in Lean

From the project root, run:

```sh
lake env lean VersionSpaceHalving.lean
```

If using VS Code with the Lean extension, open the project folder and run
`Lean: Restart File` after changing Lake or toolchain files.

## Connection to the Interactive Proof-Tree Presentation

The proof is structured to expose the main proof-tree steps: splitting the
version space into true and false predictions, branching on the observed label,
deriving the relevant majority inequality in each branch, applying arithmetic,
and translating the filtered subset back into the update operation.

These named intermediate steps and comments are intended to support an
interactive presentation where each node corresponds to a Lean proof state or
tactic step.
