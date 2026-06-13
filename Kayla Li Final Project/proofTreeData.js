const proofTree = {
  id: "0",
  title: "Initial theorem statement",
  status: "explanatory",
  mathGoal:
    "Show that if the majority-vote learner makes a mistake on coordinate j, then updating the version space using the true label y keeps at most half of the original hypotheses.",
  leanStateBefore: `{n : Nat} (S : VersionSpace n) (j : Fin n) (y : Bool)
(hMistake : majorityPrediction S j ≠ y)
⊢ 2 * (update S j y).card ≤ S.card`,
  tactic: `-- Begin the proof of mistake_halves_version_space`,
  leanStateAfter: `{n : Nat} (S : VersionSpace n) (j : Fin n) (y : Bool)
(hMistake : majorityPrediction S j ≠ y)
⊢ 2 * (update S j y).card ≤ S.card`,
  explanation:
    "The theorem formalizes one step of the halving argument. The current version space S is a finite set of candidate patterns. The learner predicts by majority vote among the patterns in S. If the prediction is wrong, then the patterns consistent with the true label must form a minority side, so the update keeps at most half of S.",
  wrongMove: `omega`,
  whyWrong:
    "At the start, the goal is not just an arithmetic fact. Lean does not yet know how `update`, `majorityPrediction`, `predictTrue`, and `predictFalse` are related. We first need to expose the combinatorial structure of the version space.",
  children: [
    {
      id: "1",
      title: "Split the version space into true and false predictors",
      status: "correct",
      mathGoal:
        "Establish that every pattern in S belongs to exactly one of two groups: those predicting true at j and those predicting false at j.",
      leanStateBefore: `S : VersionSpace n
j : Fin n
y : Bool
hMistake : majorityPrediction S j ≠ y
⊢ 2 * (update S j y).card ≤ S.card`,
      tactic: `have hsum :
    (predictTrue S j).card + (predictFalse S j).card = S.card :=
  predictTrue_add_predictFalse_card S j`,
      leanStateAfter: `S : VersionSpace n
j : Fin n
y : Bool
hMistake : majorityPrediction S j ≠ y
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j y).card ≤ S.card`,
      explanation:
        "This is the key counting fact. Since labels are Boolean, every pattern predicts either true or false at coordinate j. Therefore the true-predicting and false-predicting subsets partition S, and their cardinalities add up to S.card.",
      wrongMove: `simp [update]`,
      whyWrong:
        "Unfolding `update` alone only reveals a filter by the unknown label y. It does not tell Lean whether this update is the true-predicting side or the false-predicting side, and it does not provide the partition equation needed for the halving argument.",
      children: [
        {
          id: "2",
          title: "Case split on the true label y",
          status: "correct",
          mathGoal:
            "Separate the proof into the two possible observed labels, because updating by false and updating by true correspond to different filtered subsets.",
          leanStateBefore: `S : VersionSpace n
j : Fin n
y : Bool
hMistake : majorityPrediction S j ≠ y
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j y).card ≤ S.card`,
          tactic: `cases y`,
          leanStateAfter: `-- Case y = false:
S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j false).card ≤ S.card

-- Case y = true:
S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j true).card ≤ S.card`,
          explanation:
            "The theorem is symmetric in spirit, but not syntactically symmetric in Lean. When y is false, the update should become `predictFalse S j`. When y is true, the update should become `predictTrue S j`. The case split makes that distinction explicit.",
          wrongMove: `simp [update, predictTrue, predictFalse]`,
          whyWrong:
            "Without splitting on y, Lean cannot reduce the update to the true side or the false side. The proof needs to know which label is the real one before it can choose the correct half of the partition.",
          children: [
            {
              id: "3A",
              title: "False-label branch",
              status: "explanatory",
              mathGoal:
                "In the branch y = false, prove that the false-consistent update has at most half the original version space.",
              leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j false).card ≤ S.card`,
              tactic: `-- Work in the case y = false.`,
              leanStateAfter: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j false).card ≤ S.card`,
              explanation:
                "If the true label is false but the learner made a mistake, then the learner must have predicted true. Because the learner predicts true when the true-predicting side is at least as large as the false-predicting side, the false side is no larger than the true side.",
              wrongMove: `have hFalse_gt_true :
    (predictTrue S j).card < (predictFalse S j).card := by
  ...`,
              whyWrong:
                "This reverses the meaning of the mistake. If y = false and the learner is wrong, the learner predicted true, so the true-predicting side must be at least as large as the false-predicting side, not smaller.",
              children: [
                {
                  id: "4A",
                  title: "Derive false-side is at most true-side",
                  status: "correct",
                  mathGoal:
                    "Use the mistake assumption to prove that the false-predicting side is no larger than the true-predicting side.",
                  leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j false).card ≤ S.card`,
                  tactic: `have hFalse_le_true :
    (predictFalse S j).card ≤ (predictTrue S j).card := by
  by_contra hnot
  have hpred : majorityPrediction S j = false := by
    simp [majorityPrediction, hnot]
  exact hMistake hpred`,
                  leanStateAfter: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hFalse_le_true : (predictFalse S j).card ≤ (predictTrue S j).card
⊢ 2 * (update S j false).card ≤ S.card`,
                  explanation:
                    "The proof argues by contradiction. If the false side were not at most the true side, then the condition used by `majorityPrediction` would fail, so the learner would predict false. But in this branch, `hMistake` says the prediction is not false. That contradiction proves the false side is at most the true side.",
                  wrongMove: `simp [majorityPrediction] at hMistake`,
                  whyWrong:
                    "Simply simplifying the majority definition does not directly extract the inequality Lean needs. The proof must explicitly reason about the `if` condition inside `majorityPrediction`, which is why the contradiction argument introduces `hnot`.",
                  children: [
                    {
                      id: "wrong-4A-direct-update",
                      title: "Wrong branch: prove halving from update alone",
                      status: "wrong",
                      mathGoal:
                        "Try to prove the halving inequality just by unfolding the update.",
                      leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j false).card ≤ S.card`,
                      tactic: `simp [update]`,
                      leanStateAfter: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (S.filter fun p => p j = false).card ≤ S.card`,
                      explanation:
                        "This move identifies the update as the false-labeled filter, but it still does not prove the filter has size at most half of S.",
                      wrongMove: `simp [update]`,
                      whyWrong:
                        "The missing ingredient is the majority comparison. A filtered subset can be any size in general. The proof needs `hFalse_le_true`, which comes from the mistake assumption and the definition of majority prediction.",
                      children: []
                    },
                    {
                      id: "5A",
                      title: "Use arithmetic to prove halving",
                      status: "correct",
                      mathGoal:
                        "Combine the partition equation with the inequality false-side ≤ true-side to prove that the false side has at most half of S.",
                      leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hFalse_le_true : (predictFalse S j).card ≤ (predictTrue S j).card
⊢ 2 * (update S j false).card ≤ S.card`,
                      tactic: `have hgoal : 2 * (predictFalse S j).card <= S.card := by
  omega`,
                      leanStateAfter: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hFalse_le_true : (predictFalse S j).card ≤ (predictTrue S j).card
hgoal : 2 * (predictFalse S j).card ≤ S.card
⊢ 2 * (update S j false).card ≤ S.card`,
                      explanation:
                        "At this point the remaining mathematical content is arithmetic. Since false.card ≤ true.card and true.card + false.card = S.card, twice the false side is at most the whole version space. The `omega` tactic solves this linear arithmetic obligation.",
                      wrongMove: `exact hFalse_le_true`,
                      whyWrong:
                        "`hFalse_le_true` only compares the false side to the true side. The goal is a bound comparing twice the false side to S.card. The partition equation `hsum` is also needed.",
                      children: [
                        {
                          id: "6A",
                          title: "Rewrite update as predictFalse",
                          status: "correct",
                          mathGoal:
                            "Translate the arithmetic bound on `predictFalse S j` into the theorem's goal about `update S j false`.",
                          leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ false
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hFalse_le_true : (predictFalse S j).card ≤ (predictTrue S j).card
hgoal : 2 * (predictFalse S j).card ≤ S.card
⊢ 2 * (update S j false).card ≤ S.card`,
                          tactic: `simpa [update, predictFalse] using hgoal`,
                          leanStateAfter: `-- no goals`,
                          explanation:
                            "When y is false, updating the version space keeps exactly the patterns whose label at j is false. That is definitionally the same filter as `predictFalse S j`, so `simpa [update, predictFalse]` converts `hgoal` into the branch goal.",
                          wrongMove: `simpa [update, predictTrue] using hgoal`,
                          whyWrong:
                            "In the false branch the update keeps false predictors, not true predictors. Rewriting with `predictTrue` would identify the wrong side of the partition.",
                          children: []
                        }
                      ]
                    }
                  ]
                }
              ]
            },
            {
              id: "3B",
              title: "True-label branch",
              status: "explanatory",
              mathGoal:
                "In the branch y = true, prove that the true-consistent update has at most half the original version space.",
              leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j true).card ≤ S.card`,
              tactic: `-- Work in the case y = true.`,
              leanStateAfter: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j true).card ≤ S.card`,
              explanation:
                "If the true label is true but the learner made a mistake, then the learner must have predicted false. Because the learner predicts true when false.card ≤ true.card, a false prediction means that condition must fail.",
              wrongMove: `have hFalse_le_true :
    (predictFalse S j).card ≤ (predictTrue S j).card := by
  ...`,
              whyWrong:
                "In the true-label branch, this inequality would imply that the learner predicts true, which contradicts the mistake assumption. The proof needs the opposite comparison: the true side is at most the false side.",
              children: [
                {
                  id: "4B",
                  title: "Derive that false-side is strictly larger",
                  status: "correct",
                  mathGoal:
                    "Show that the condition for predicting true must be false.",
                  leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j true).card ≤ S.card`,
                  tactic: `have hnot :
    ¬ ((predictFalse S j).card ≤ (predictTrue S j).card) := by
  intro hle
  have hpred : majorityPrediction S j = true := by
    simp [majorityPrediction, hle]
  exact hMistake hpred`,
                  leanStateAfter: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hnot : ¬ ((predictFalse S j).card ≤ (predictTrue S j).card)
⊢ 2 * (update S j true).card ≤ S.card`,
                  explanation:
                    "The majority rule predicts true whenever false.card ≤ true.card, including ties. So in the true-label branch, a mistaken prediction means this condition cannot hold. The proof records that fact as `hnot`.",
                  wrongMove: `have hFalse_lt_true :
    (predictFalse S j).card < (predictTrue S j).card := by
  ...`,
                  whyWrong:
                    "This is the wrong direction. If the true label is true and the prediction is mistaken, the learner predicted false, meaning the false side must be strictly larger than the true side.",
                  children: [
                    {
                      id: "wrong-4B-reuse-false-branch",
                      title: "Wrong branch: reuse the false-label inequality",
                      status: "wrong",
                      mathGoal:
                        "Try to reuse the comparison from the y = false branch.",
                      leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
⊢ 2 * (update S j true).card ≤ S.card`,
                      tactic: `have hFalse_le_true :
    (predictFalse S j).card ≤ (predictTrue S j).card := by
  ...`,
                      leanStateAfter: `-- This is not the useful comparison in the y = true branch.`,
                      explanation:
                        "This repeats the inequality from the false-label branch, but the meaning of a mistake changes when the true label changes.",
                      wrongMove: `have hFalse_le_true :
    (predictFalse S j).card ≤ (predictTrue S j).card := by
  ...`,
                      whyWrong:
                        "If false.card ≤ true.card, then the majority rule predicts true. But in this branch, predicting true would be correct, not a mistake. Therefore the proof needs to show that this inequality is false.",
                      children: []
                    },
                    {
                      id: "5B",
                      title:
                        "Convert strict comparison into true-side is at most false-side",
                      status: "correct",
                      mathGoal:
                        "Turn the failure of false.card ≤ true.card into the useful arithmetic inequality true.card ≤ false.card.",
                      leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hnot : ¬ ((predictFalse S j).card ≤ (predictTrue S j).card)
⊢ 2 * (update S j true).card ≤ S.card`,
                      tactic: `have hTrue_le_false :
    (predictTrue S j).card ≤ (predictFalse S j).card := by
  exact le_of_lt (lt_of_not_ge hnot)`,
                      leanStateAfter: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hnot : ¬ ((predictFalse S j).card ≤ (predictTrue S j).card)
hTrue_le_false : (predictTrue S j).card ≤ (predictFalse S j).card
⊢ 2 * (update S j true).card ≤ S.card`,
                      explanation:
                        "Lean turns the negated comparison `¬ false.card ≤ true.card` into the strict inequality `true.card < false.card`, and then weakens it to `true.card ≤ false.card`. This is the inequality needed for the halving arithmetic.",
                      wrongMove: `exact lt_of_not_ge hnot`,
                      whyWrong:
                        "`lt_of_not_ge hnot` gives a strict inequality, but the next arithmetic step is set up to use a non-strict inequality. The proof converts the strict result into `≤` using `le_of_lt`.",
                      children: [
                        {
                          id: "6B",
                          title: "Use arithmetic to prove halving",
                          status: "correct",
                          mathGoal:
                            "Combine the partition equation with the inequality true-side ≤ false-side to prove that the true side has at most half of S.",
                          leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hnot : ¬ ((predictFalse S j).card ≤ (predictTrue S j).card)
hTrue_le_false : (predictTrue S j).card ≤ (predictFalse S j).card
⊢ 2 * (update S j true).card ≤ S.card`,
                          tactic: `have hgoal : 2 * (predictTrue S j).card <= S.card := by
  omega`,
                          leanStateAfter: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hnot : ¬ ((predictFalse S j).card ≤ (predictTrue S j).card)
hTrue_le_false : (predictTrue S j).card ≤ (predictFalse S j).card
hgoal : 2 * (predictTrue S j).card ≤ S.card
⊢ 2 * (update S j true).card ≤ S.card`,
                          explanation:
                            "Now the arithmetic mirrors the false-label branch. Since the true side is no larger than the false side, and the two sides add up to the whole version space, twice the true side is at most S.card.",
                          wrongMove: `have hgoal : 2 * (predictFalse S j).card <= S.card := by
  omega`,
                          whyWrong:
                            "In the true branch, the update keeps the true-predicting hypotheses. Bounding the false side would not prove the theorem's current goal.",
                          children: [
                            {
                              id: "7B",
                              title: "Rewrite update as predictTrue",
                              status: "correct",
                              mathGoal:
                                "Translate the arithmetic bound on `predictTrue S j` into the theorem's goal about `update S j true`.",
                              leanStateBefore: `S : VersionSpace n
j : Fin n
hMistake : majorityPrediction S j ≠ true
hsum : (predictTrue S j).card + (predictFalse S j).card = S.card
hnot : ¬ ((predictFalse S j).card ≤ (predictTrue S j).card)
hTrue_le_false : (predictTrue S j).card ≤ (predictFalse S j).card
hgoal : 2 * (predictTrue S j).card ≤ S.card
⊢ 2 * (update S j true).card ≤ S.card`,
                              tactic: `simpa [update, predictTrue] using hgoal`,
                              leanStateAfter: `-- no goals`,
                              explanation:
                                "When y is true, updating the version space keeps exactly the patterns whose label at j is true. That is definitionally the same filter as `predictTrue S j`, so `simpa [update, predictTrue]` closes the branch.",
                              wrongMove: `simpa [update, predictFalse] using hgoal`,
                              whyWrong:
                                "In the true branch the update keeps true predictors, not false predictors. Rewriting with `predictFalse` would refer to the wrong subset.",
                              children: []
                            }
                          ]
                        }
                      ]
                    }
                  ]
                }
              ]
            }
          ]
        }
      ]
    }
  ]
};
