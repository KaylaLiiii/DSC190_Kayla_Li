/-
This file proves the one-step halving theorem for finite version spaces.

For a fixed coordinate `j`, the version space splits into the hypotheses that
predict `true` and those that predict `false`.  The majority rule predicts the
larger side.  Therefore, whenever the majority prediction is mistaken, the
surviving hypotheses lie in the smaller side, so the updated version space has
at most half the original cardinality.
-/

import Mathlib.Data.Finset.Card
import Mathlib.Tactic

namespace VersionSpaceHalving

abbrev Label : Type := Bool

abbrev Pattern (n : Nat) : Type :=
  Fin n → Label

abbrev VersionSpace (n : Nat) : Type :=
  Finset (Pattern n)

def predictTrue {n : Nat} (S : VersionSpace n) (j : Fin n) : VersionSpace n :=
  S.filter fun p => p j = true

def predictFalse {n : Nat} (S : VersionSpace n) (j : Fin n) : VersionSpace n :=
  S.filter fun p => p j = false

def majorityPrediction {n : Nat} (S : VersionSpace n) (j : Fin n) : Label :=
  if (predictFalse S j).card ≤ (predictTrue S j).card then
    true
  else
    false

def update {n : Nat} (S : VersionSpace n) (j : Fin n) (y : Bool) : VersionSpace n :=
  S.filter fun p => p j = y

lemma predictTrue_add_predictFalse_card
    {n : Nat} (S : VersionSpace n) (j : Fin n) :
    (predictTrue S j).card + (predictFalse S j).card = S.card := by
  -- Split Node 1: count the hypotheses satisfying `p j = true` and not satisfying it.
  have h :=
    Finset.card_filter_add_card_filter_not
      (s := S) (p := fun p : Pattern n => p j = true)

  -- Split Node 2: identify "not true" with "false" for Boolean labels.
  have hfalse :
      S.filter (fun p : Pattern n => ¬ (p j = true))
        =
      S.filter (fun p : Pattern n => p j = false) := by
    ext p
    cases hp : p j <;> simp [hp]

  -- Split Node 3: rewrite the generic filter split as the true/false version-space split.
  rw [hfalse] at h
  simpa [predictTrue, predictFalse] using h

-- Proof-tree Node 0: state the halving theorem for one mistaken majority prediction.
theorem mistake_halves_version_space
    {n : Nat} (S : VersionSpace n)
    (j : Fin n) (y : Bool)
    (hMistake : majorityPrediction S j ≠ y) :
    2 * (update S j y).card <= S.card := by
  -- Proof-tree Node 1: split the version space into true-predicting and false-predicting parts.
  have hsum :
      (predictTrue S j).card + (predictFalse S j).card = S.card :=
    predictTrue_add_predictFalse_card S j

  -- Proof-tree Node 2: branch on the actual label revealed at coordinate `j`.
  cases y

  · -- Proof-tree Node 3A: false case; a mistake means the majority prediction was `true`.
    -- Proof-tree Node 4A: derive that the false side is no larger than the true side.
    have hFalse_le_true :
        (predictFalse S j).card ≤ (predictTrue S j).card := by
      by_contra hnot

      -- Proof-tree Node 4A.1: if false were larger, majority prediction would be `false`.
      have hpred : majorityPrediction S j = false := by
        simp [majorityPrediction, hnot]

      -- Proof-tree Node 4A.2: contradiction with the assumed mistaken prediction.
      exact hMistake hpred

    -- Proof-tree Node 5A: arithmetic converts the majority inequality and split equation into halving.
    have hgoal : 2 * (predictFalse S j).card <= S.card := by
      omega

    -- Proof-tree Node 6A: translate the false-predicting subset into the update by label `false`.
    simpa [update, predictFalse] using hgoal

  · -- Proof-tree Node 3B: true case; a mistake means the majority prediction was `false`.
    -- Proof-tree Node 4B: show that false side cannot be no larger than true side.
    have hnot :
        ¬ ((predictFalse S j).card ≤ (predictTrue S j).card) := by
      intro hle

      -- Proof-tree Node 4B.1: if false side were no larger, majority prediction would be `true`.
      have hpred : majorityPrediction S j = true := by
        simp [majorityPrediction, hle]

      -- Proof-tree Node 4B.2: contradiction with the assumed mistaken prediction.
      exact hMistake hpred

    -- Proof-tree Node 5B: convert the strict majority fact into `true ≤ false` for arithmetic.
    have hTrue_le_false :
        (predictTrue S j).card ≤ (predictFalse S j).card := by
      exact le_of_lt (lt_of_not_ge hnot)

    -- Proof-tree Node 6B: arithmetic proves the true side is at most half the version space.
    have hgoal : 2 * (predictTrue S j).card <= S.card := by
      omega

    -- Proof-tree Node 7B: translate the true-predicting subset into the update by label `true`.
    simpa [update, predictTrue] using hgoal

end VersionSpaceHalving
