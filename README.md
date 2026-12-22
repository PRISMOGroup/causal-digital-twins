# A Causal Approach to Probabilistic Digital Twins in Precision Medicine

This repository contains the synthetic experiments for a causal computational framework for probabilistic digital twins. A specified directed acyclic graph (DAG) and structural causal model (SCM) connect patient characteristics, prescribed treatment, effective treatment and adverse effects. The experiments examine observational predictions, the comparison of admissible adjustment sets, and risk estimation under stochastic dose interventions.

The benchmark uses a simulated cohort with continuous, binary, ordinal and categorical variables. Aggregate calibration values are supplied in `calibration_parameters.json`; the supported workflow does not require patient-level REQUITE data. The intervention experiments use the known generating SCM as an oracle against which estimates or simulated policy responses can be evaluated.

## Installation

The commands below use Python 3.12. Start in the repository root, which contains this README, `requirements.txt`, `reproduce.py`, the notebooks and the input files.

To obtain a new copy:

```bash
git clone https://github.com/PRISMOGroup/causal-digital-twins.git
cd causal-digital-twins
```

If you already have a local copy, use that directory instead.

### Windows PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Linux or macOS

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

### Install dependencies and the notebook kernel

With the environment active:

```bash
python -m pip install -r requirements.txt
python -m ipykernel install --sys-prefix --name python3 --display-name "Python (causal-digital-twins)"
```

The kernel registration associates the `python3` kernel used by the runner with this environment. See the [IPython kernel documentation](https://ipython.readthedocs.io/en/stable/install/kernel_install.html) for environment-specific kernel setup.

The scientific packages are pinned in [requirements.txt](requirements.txt); IPython, IPykernel and nbconvert use bounded version ranges. The notebooks retain historical Python 3.10.19 metadata, which is not an environment lock or evidence that the current dependency set was tested with that interpreter.

## Run the workflow

Inspect the execution order without running the analyses:

```bash
python reproduce.py --list
```

Run the complete workflow:

```bash
python reproduce.py
```

Run an individual stage, for example:

```bash
python reproduce.py generate
python reproduce.py 2
python reproduce.py 3-s5
```

The available stage names and their execution order are:

| Stage | Notebook | Purpose |
| --- | --- | --- |
| `generate` | [Generate_REQUITE_like_data_v3_continuous_json_only.ipynb](Generate_REQUITE_like_data_v3_continuous_json_only.ipynb) | Generate the complete synthetic cohort, the cohort with initial missingness, and SCM parameter files. |
| `1` | [Experiment_1_exploratory_observational.ipynb](Experiment_1_exploratory_observational.ipynb) | Compare observational predictions across admissible and deliberately inadmissible covariate sets. |
| `2` | [Experiment_2_agreement_v3_weight_sensitivity.ipynb](Experiment_2_agreement_v3_weight_sensitivity.ipynb) | Rank the five candidate adjustment sets and examine sensitivity to the scoring weights. |
| `3-s5` | [Experiment_3_S5_Stochastic_Intervention.ipynb](Experiment_3_S5_Stochastic_Intervention.ipynb) | Compare the oracle, continuous g-computation and a Categorical–Dirichlet Bayesian network using the fixed S5 adjustment set. |
| `3-all` | [Experiment_3_All_Adjustment_Sets_Stochastic_Intervention.ipynb](Experiment_3_All_Adjustment_Sets_Stochastic_Intervention.ipynb) | Compare intervention-risk estimates for all five fixed adjustment sets on a common target population. |
| `4` | [Experiment_4_Prescribed_to_Effective_Stochastic_Intervention_confusion_matrix.ipynb](Experiment_4_Prescribed_to_Effective_Stochastic_Intervention_confusion_matrix.ipynb) | Propagate prescribed-dose interventions through the SCM and examine additional variability in realized effective dose. |

[reproduce.py](reproduce.py) executes each notebook in a fresh kernel with the repository root as the working directory. Executed notebook copies are saved in `executed/`; source notebooks are not overwritten. The runner supplies default values `PYTHONHASHSEED=0` and `MPLBACKEND=Agg` unless those environment variables are already set.

Stages `1` and `2` automatically run `generate` first if their required synthetic cohort or generated edge-weight file is absent. Existing files are reused when both are present. After changing the calibration JSON or generator settings, run `generate` explicitly to refresh those inputs. The full workflow always starts with generation.

For interactive use, open the notebooks in a Jupyter-compatible editor, select the environment's kernel and run all cells from a fresh kernel. Keep the repository root as the working directory. A Jupyter interface is optional and is not included in the requirements; for JupyterLab, install it with `python -m pip install jupyterlab`, then launch `python -m jupyterlab` from the repository root.

## Input files and dependencies

| File | Role |
| --- | --- |
| [calibration_parameters.json](calibration_parameters.json) | Eight continuous-variable ranges and five target binary prevalences used by the JSON-only generator. |
| [edge_list.csv](edge_list.csv) | The supplied DAG: 20 variables and 36 directed edges, including `Effective Treatment -> Side Effects`. Its unit-valued weights describe graph connectivity; generated structural coefficients are saved separately. |
| [adj_sets_overview.csv](adj_sets_overview.csv) | The five candidate adjustment sets, retaining their original identifiers and variable labels. |
| [adjacency.csv](adjacency.csv) | The same graph as a matrix, with **rows representing children/targets and columns representing parents/sources**. |

Experiment 2 also requires [Optimization_adjustment_sets_cambio_distribuzioni_JS_div_MCMC_final_version_empiric.ipynb](Optimization_adjustment_sets_cambio_distribuzioni_JS_div_MCMC_final_version_empiric.ipynb). The driver reads selected code cells from this historical helper automatically. It is not a separate stage to execute first. The driver loads the original reduced-DAG builder by cell index and the updated scoring routines by cell tag.

Experiments 1 and 2 use the graph/adjustment CSVs and the generator's synthetic files. Experiment 1 reads the complete cohort; Experiment 2 starts from the cohort with initial missingness.

Both Experiment 3 notebooks and Experiment 4 reconstruct their frozen SCM internally and can run independently of the earlier stages. They embed their own calibration configuration rather than reading the JSON at runtime. Changing `calibration_parameters.json` alone therefore does not change those experiments. The S5 notebook also checks any existing complete and missing synthetic CSVs against its reconstruction; incompatible saved files can cause that consistency check to fail.

## What each experiment measures

### Generation

The JSON-only generator creates 2,000 synthetic records with seed `42`, including continuous prescribed and effective doses and a binary `Side Effects` outcome. Initial missingness combines MCAR, MAR and block mechanisms, also with seed `42`, with a nominal missing fraction of 10% over eligible columns. This is a target fraction, not an exact cell count.

The generator writes these files in the repository root:

```text
synthetic_dag_data_noisy_requite_v3_continuous.csv
synthetic_dag_data_noisy_requite_v3_continuous_missing.csv
synthetic_dag_data_noisy_requite_v3_continuous_edge_weights.csv
synthetic_dag_data_noisy_requite_v3_continuous_intercepts.csv
synthetic_dag_data_noisy_requite_v3_continuous_latent_data.csv
synthetic_dag_data_noisy_requite_v3_continuous_missingness_report.csv
synthetic_dag_data_noisy_requite_v3_continuous_generation_params.csv
```

### Experiment 1: observational probabilities

Bayesian networks, logistic regression and Random Forest are compared across five admissible and six deliberately inadmissible covariate sets. Predictions are evaluated at observed patient profiles on the same held-out population and summarized within observed effective-dose bands, using cut points `40.05`, `50` and `56`.

These are observational prediction comparisons. The between-set spread of the curves describes variation across fitted representations; it is not an intervention effect or a confidence interval. The output includes patient-level predictions, the set catalogue, observed frequencies and a manifest describing the shared population.

### Experiment 2: adjustment-set ranking and weight sensitivity

One additional heterogeneous missingness scenario is applied to the initially incomplete cohort. With seed `20261021`, per-covariate masking probabilities are sampled between `0.01` and `0.15`; exposure and outcome are protected from this additional mask. The same scenario is used throughout the ranking analysis.

The Brier evaluation uses the original reduced networks, four dose bands, 50 training bootstrap replicates and the same fixed set of 196 individuals. Discrete covariates retain their original states. Continuous covariates use terciles learned on the training pool.

Agreement and robustness use empirical risks at effective doses ≤50 and >50. Within each set and perturbation level, both rates are standardized to the same empirical weights over profiles represented in both dose groups. Agreement compares each contrast with the median across candidates. At zero, the reference cohort is used directly. The historical 1% and 2% perturbations can mask dose and outcome as well as covariates. Support and weights are recalculated at each level. If a pair cannot be estimated, the program writes a diagnostic.

The composite score combines five distinct criteria:

| Criterion | Effective baseline weight |
| --- | ---: |
| Mean test Brier score | 0.20 |
| Test-Brier variability | 0.25 |
| Agreement of adjusted high–low dose-risk contrasts across candidate sets | 0.20 |
| Mean entry-level availability of the retained covariates | 0.10 |
| Jensen–Shannon robustness | 0.25 |

The variability weight is the sum of two historical coefficients, `0.15 + 0.10`, which multiply the same component. Entry-level availability is computed separately from the complete-case fraction.

Weight sensitivity uses 10,000 draws over the five-component weight simplex, one-component-at-a-time paths and benchmark weight choices. It keeps the cohort, missingness scenario, fitted results and score normalization fixed. Winner frequencies summarize this weight exploration; they do not measure the probability that a set gives the true causal effect.

### Experiment 3: stochastic interventions on effective dose

The single-set analysis uses the fixed set:

```text
S5 = Breast Volume, Genetic Factors, Prescribed Treatment RT, Modifying Factors
```

S5 is specified in the notebook; it is not selected automatically from the Experiment 2 ranking. The analysis compares the known SCM oracle, continuous g-computation using histogram gradient boosting, and a Categorical–Dirichlet Bayesian network.

Policies tilt the effective-dose distribution within each individual's natural dose band for `delta = -2, -1, 0, 1, 2`. The `delta = 0` reference resamples within the band and is distinct from leaving every individual's observed dose unchanged. Model structures and discretizations remain fixed across policies. Paired bootstrap intervals and Dirichlet posterior intervals are exported separately because they describe different sources of uncertainty.

The all-set notebook compares S1–S5 using a shared target, dose policies, oracle and bootstrap row indices. Its default fitting populations and discretizations are set-specific. It does not recompute the Experiment 2 functional or account for uncertainty from selecting an adjustment set.

Default settings in both notebooks include 2,000 training rows before complete-case selection, a 2,000-person target, 16 policy draws per individual for the continuous model and oracle, 200 paired training bootstraps and 20,000 BN posterior draws. BN policy risks use sub-band probabilities obtained directly from the policy distribution, also within each bootstrap replicate. The zero-fraction historical masking step is disabled, which gives 738 complete S5 training observations in both notebooks. In the all-set notebook, setting `RUN_PROFILE = "quick"` reduces bootstrap replicates to 20; this is a notebook setting, not a command-line option.

### Experiment 4: prescribed dose, effective dose and adverse-effect risk

Policies act on prescribed treatment within each individual's prescribed-dose class. Changes propagate through the known SCM to effective treatment and adverse-effect probabilities, including both the direct prescribed-dose-to-outcome path and the path through effective dose. Effective-dose classes may change even though prescribed-dose classes are preserved.

The class-transition matrices describe simulated movements between dose classes. This experiment evaluates SCM propagation, rather than fitted-classifier accuracy or a comparison of estimated Bayesian networks. Individual risks are also evaluated by numerical quadrature with convergence checks.

The additional delivery-variability analysis uses `eta = 0, 1, 2, 4` and 512 paired realization draws per individual. It models realized effective dose with additional independent variability, using a normal distribution centered on the nominal SCM dose and truncated below at zero. At `eta = 0`, realized dose equals nominal dose exactly. The analysis evaluates dose distributions, transitions and risks as illustrative synthetic sensitivity scenarios. Policy contrasts use the `delta = 0` reference at the same variability level.

## Where to find the results

Paths below are relative to the repository root and refer to the default settings.

| Analysis | Output directory | Main files |
| --- | --- | --- |
| Executed notebooks | `executed/` | Notebook copies containing the newly executed cells and their outputs. |
| Experiment 1 | `figures/exp1/` | `experiment_1_observational_probability_curves.csv`, `experiment_1_observational_patient_predictions.csv`, `experiment_1_observational_manifest.json`. |
| Experiment 2 | `figures/exp2_heterogeneous_seed_20261021/` | `experiment_2_ranking.csv`, `experiment_2_entry_availability.csv`, `experiment_2_variable_missingness.csv`, `experiment_2_run_configuration.csv`. |
| Weight sensitivity | `figures/exp2_heterogeneous_seed_20261021/weight_sensitivity/` | `joint_summary.csv`, `benchmark_results.csv`, `pairwise_comparisons.csv`, plots of winner shares and weight paths. |
| Experiment 3, S5 | `figures/experiment_3_s5_categorical_bn/v3_continuous_frozen/seed_20261021/` | `policy_risks_and_contrasts.csv`, `oracle_error_summary.csv`, `bn_posterior_intervals.csv`, `bn_support_diagnostics.csv`, `configuration.json`. |
| Experiment 3, all sets | `exp3_all_sets/<run-id>/` | `comparison/benchmark_comparison.csv`, `comparison/policy_results_percent_and_pp.csv`, `comparison/training_samples.csv`, per-set results under `sets/`, and shared data under `common/`. |
| Experiment 4 | `figures/experiment_prescribed_to_effective/frozen_scm/` | `policy_summary.csv`, `effective_class_transitions.csv`, `individual_pre_post_risks.csv`, `experiment_configuration.json`. |
| Additional delivery variability | `figures/experiment_prescribed_to_effective/frozen_scm/delivery_variability/` | `delivery_policy_summary.csv`, `delivery_transition_matrices.csv`, `delivery_individual_risks.csv`, `delivery_configuration.json`. |

Each all-set benchmark creates a unique run directory and writes `completion.json` at the end. Most other stages reuse their configured output paths, so copy earlier results before rerunning if you want to retain them. Generated synthetic CSVs and the output directories above are excluded by the supplied [.gitignore](.gitignore).

## Reproducibility and interpretation

- Start from fresh kernels and retain the configuration for each run. Some source notebooks contain saved outputs from earlier executions; those displays do not establish the result of a new run.
- Experiment 2 preserves the historical graph-node iteration orders for the 1% and 2% perturbations. At zero, the reference cohort is used directly. The bootstrap and weight-sensitivity summaries condition on the configured missingness scenario and preprocessing.
- The single-S5 and all-set notebooks use the same S5 complete cases under the default settings. Compare the training summaries and configurations if changing the fitting populations or enabling the optional historical masking operation.
- Read complete-case counts, rankings and estimator errors from the newly generated tables and manifests. They depend on the notebook's fitting population, preprocessing and settings; they are not fixed reference constants in this README.
- Preserve the distinction between probabilities, percentages and percentage points. The all-set `policy_results_percent_and_pp.csv` explicitly reports percentages and percentage points; several underlying result and draw files use probabilities on the 0–1 scale.
- The reported bootstrap and posterior analyses condition on specified graphs, policies, representations and data-processing choices. They do not establish robustness to every alternative causal model or missingness mechanism.
- Full numerical agreement with a manuscript result requires the matching code, settings, dependencies and manuscript revision. The output map above identifies analyses and files without assuming that table or figure numbers remain unchanged across revisions.
