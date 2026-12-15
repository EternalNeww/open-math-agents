import Mathlib

/-!
# Large powers of products of random hyperplane projections

Source: Yaroslav Bulatov, https://mathoverflow.net/questions/485413 (CC BY-SA 4.0).
Follow-up of the card `mo-485413`, whose formal statement bundles weaker claims and was flagged as a
mis-stated version. The asker observed empirically that
`Tr(A^(2s)) <= ||A^s||_F^2 <= Tr(A^s)`, where `A` is a product of `d` random projections
`I - v v^T` with independent uniform directions `v` on the unit sphere of `R^d`; the lower inequality
is Cauchy-Schwarz, and the upper one "appears to require large d or s".

This problem asks what happens to the upper inequality when the power `s` grows with the dimension
`d >= 3` fixed: its strict failure `Tr(A^s) < ||A^s||_F^2` keeps a probability bounded away from
zero for every large `s`, including even `s`.

The sphere carries its Euclidean topology. The rotation-invariant probability law on the sphere is the
uniform law; the product measure samples the `d` independent directions.
-/

namespace OMA.S_mo_485413_large_power
open Matrix MeasureTheory
abbrev E (d : ℕ) := EuclideanSpace ℝ (Fin d)
abbrev Sphere (d : ℕ) := Metric.sphere (0:E d) 1
abbrev Mat (d : ℕ) := Matrix (Fin d) (Fin d) ℝ

/-- The projection `I - v v^T` onto the hyperplane orthogonal to the unit vector `v`. -/
noncomputable def proj {d : ℕ} (v : Sphere d) : Mat d :=
  1 - vecMulVec (fun i => v.val i) (fun i => v.val i)

/-- The product of the projections `I - v_i v_i^T`. -/
noncomputable def walk {d k : ℕ} (w : Fin k → Sphere d) : Mat d :=
  (List.ofFn (fun i => proj (w i))).prod

/-- The squared Frobenius norm. -/
def froSq {d : ℕ} (M : Mat d) : ℝ := ∑ i, ∑ j, (M i j)^2

noncomputable def sphereAction {d : ℕ} (U : E d ≃ₗᵢ[ℝ] E d) (v : Sphere d) : Sphere d :=
  ⟨U v.val, by simp⟩

/-- Invariance of a measure on the sphere under every orthogonal transformation. -/
def orthInvariant {d : ℕ} (μ : Measure (Sphere d)) : Prop :=
  ∀ U : E d ≃ₗᵢ[ℝ] E d, MeasurePreserving (sphereAction U) μ μ

theorem main :
    ∀ (d : ℕ), 3 ≤ d → ∀ (μ : Measure (Sphere d)) [IsProbabilityMeasure μ], orthInvariant μ →
      ∃ η : ℝ, 0 < η ∧ ∃ s₀ : ℕ, ∀ s : ℕ, s₀ ≤ s →
        η ≤ (Measure.pi (fun _ : Fin d => μ)).real
          {w : Fin d → Sphere d | ((walk w)^s).trace < froSq ((walk w)^s)} := by
  sorry
end OMA.S_mo_485413_large_power
