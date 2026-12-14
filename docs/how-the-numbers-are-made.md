# Where the numbers come from

Every figure in the abstract is computed by a script in this repository from the published
O'Hara-Rudy 2011 model. None is typed in by hand. This file traces one of them, gamma = 7.49, from
the command line to the printed value, so the chain can be checked rather than taken on trust.

## Run it

```
.venv/bin/python show_one_number.py                 # men,   7.49, about a minute
.venv/bin/python show_one_number.py --sex female    # women, 9.33
```

The script prints every intermediate quantity. It reads nothing from `results/` -- the number is
computed in the process you are watching.

## The chain, in six steps

**1. The model.** `chanmap/cellmodel.py` loads the O'Hara-Rudy 2011 human ventricular myocyte from
the Chaste project's curated CellML (`data/ohara_rudy_2011_endo.cellml`, downloaded on first use,
not edited). The endocardial baseline conductances are the paper's: g_Ks = 0.0034, g_NaL = 0.0075.

**2. The heart being studied.** `chanmap/tables.py` holds Peirlinck 2021's sex x wall-layer
factors. Each conductance is multiplied by the factor for that sex and layer, and the cell is paced
300 beats at the chosen cycle length so it reaches steady state. The feature vector is the
resulting action potential of the endocardial, midmyocardial and epicardial cell, sampled at 500 Hz
from 0 to 600 ms and concatenated: 3 x 300 = 900 numbers.

**3. The perturbation.** Each conductance in turn is raised by 10% and the cell re-paced. Raising
I_Ks by 10% moves the male beat by at most 2.211 mV; late I_Na by 2.712 mV.

**4. The sensitivity matrix.** `sensitivity_matrix` in `chanmap/identifiability.py` is three lines:

    def sensitivity_matrix(y0, y_plus, rel_step):
        """S[:, j] = (y_plus[j] - y0) / log(1 + rel_step)."""
        return np.stack([(yp - y0) / np.log1p(rel_step) for yp in y_plus], axis=1)

Column j is how the whole beat moves per unit change in the log of conductance j. Dividing by
log(1.1) rather than 0.1 is what makes it a derivative with respect to *log* conductance, so the
columns are comparable across conductances with completely different units.

**5. The angle.** Scale both columns to unit length and take their dot product. For men at 60 bpm
it is -0.982173, which is an angle of **169.17 degrees**. Two conductances whose columns are 180
degrees apart change the beat in exactly opposite ways: any rise in one can be cancelled by a fall
in the other, and no measurement of that beat can say which happened. 169 degrees is very close to
that. This single number is the finding; everything after it is arithmetic.

**6. The index.** The collinearity index of Brun et al. 2001 (*Water Resour Res* 37:1015) turns the
angle into a scalar: gamma = 1 / sqrt(smallest eigenvalue of S_n^T S_n), with S_n the column-scaled
matrix. For men the eigenvalues are 0.017827 and 1.982173, so gamma = 1/sqrt(0.017827) = 7.4896.
Brun's own guidance is that gamma above about 10-15 means a subset is practically non-identifiable.

    def collinearity_index(S, cols):
        Sn = S[:, cols] / np.linalg.norm(S[:, cols], axis=0, keepdims=True)
        lam = np.linalg.eigvalsh(Sn.T @ Sn)
        return float(1.0 / np.sqrt(max(lam[0], 1e-300)))

Note that gamma uses column-*scaled* vectors. That is why it does not improve when you simply
record more data -- a point the controls below rely on.

## Every number in the abstract

| Number | What it is | Produced by | Committed at |
|---|---|---|---|
| 47%/63% | Zhang's sensitivity/specificity for LQT3 | not ours; Zhang et al., Circulation 2000;102:2849-55, PMID 11104743 | -- |
| 7.49 / 9.33 | gamma for I_Ks with late I_Na at 60 bpm | `run_drug_challenge.py` (baseline arm) | `results/drug_challenge/drug_challenge.json` |
| 4.93 | women at 150 bpm | `run_multirate_identifiability.py` | `results/multirate/multirate_4rate.json` |
| 5.09 | men, rates 2000/1000/600 ms combined | same, `--sexes male --cls 2000 1000 600` | `results/multirate/multirate_male_2000_1000_600.json` |
| 3.05 / 2.42 | gamma after 70% late-I_Na block | `run_drug_challenge.py` | `drug_challenge.json`, blocks.0.70.baseline_plus_drug |
| 7.6- / 5.3-fold | Cramer-Rao SD on late I_Na: 0.1051 to 0.0139 (men), 0.0973 to 0.0183 (women) | same | same file, `crlb.INaL` |
| 1.4-fold | the control: doubling the recording, 0.1051 to 0.0743 | same | same file, `baseline_x2` |

`results/README.md` maps every committed result file to the script that produced it and the
document that cites it. `reproduce.sh` reruns everything in dependency order.

## The two controls, and why they matter more than the headline

**Doubling the data buys 1.41, and that is just statistics.** Recording the same beat twice improves
the Cramer-Rao bound on late I_Na from 0.1051 to 0.0743 -- a factor of 1.414, and sqrt(2) = 1.4142.
Any claim has to beat that to mean anything. The drug challenge achieves 7.59.

**The drug alone is worse than useless.** Blocking late I_Na and recording once *degrades*
precision on late I_Na: 0.73x at 30% block, 0.53x at 50%, 0.30x at 70%. Only the paired
before-and-after recording helps. The information is in the difference between two recordings, not
in either one of them, which is why the abstract calls it a challenge rather than a treatment.

## Honest limits

The bounds are local -- they describe a neighbourhood of one operating point, not the whole
parameter space. They assume an unbiased estimator, so they do not constrain a method that
deliberately trades bias for variance, and a three-way classifier is such a method. The drug is
modelled as a clean fractional reduction of g_NaL, which is an idealised best case, so the
improvement it gives is an upper bound. All three are stated in `run_drug_challenge.py`'s docstring
and in the abstract's Methods.

## For a pair, the eigenvalues are unnecessary

With two parameters, S_n^T S_n is

    [ 1  c ]
    [ c  1 ]

where c is the cosine of the angle between the two normalised columns. Its eigenvalues are exactly
1 + c and 1 - c, so they always sum to 2 (the trace is 1 + 1, whatever the data does), and

    gamma = 1 / sqrt(1 - |cos theta|)

For men at 60 bpm: |cos| = 0.982173, so 1 - 0.982173 = 0.017827, and 1/sqrt(0.017827) = 7.4896.
Identical to the eigenvalue computation, because it is the same thing. For a pair, gamma can be
worked out on paper from the angle alone. (This closed form is specific to pairs; subsets of three
or more need the eigenvalues properly, which is what `analyse` computes.)

This is worth more than the shortcut. **Gamma depends on the angle between the sensitivity vectors
and not on their lengths.** Recording the same beat twice makes both vectors longer by sqrt(2) and
rotates neither, so gamma is unchanged -- not approximately, exactly, which is why the repeat
control returns 7.489598 against a baseline of 7.489598 rather than something merely close. More
data improves precision by sqrt(n) and leaves the confound exactly where it was. Only a change that
alters the physiology rotates those vectors, which is why a drug challenge works and a longer
recording cannot.
