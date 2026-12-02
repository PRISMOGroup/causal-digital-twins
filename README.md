# A Causal Approach to Probabilistic Digital Twins in Precision Medicine

Reproduction code for the synthetic breast-radiotherapy experiments in Sections 6.2–6.6 of the manuscript dated 20 November 2026. Start in the directory containing this README and `reproduce.py`.

**Per GitHub.** Estrarre lo ZIP e caricare nel repository il contenuto della cartella `causal-digital-twins/`. La cartella sorella `local-calibration/` contiene il CSV di riferimento a livello di paziente per il ricalcolo locale. Chi clona il repository può rigenerare la coorte sintetica dai parametri aggregati inclusi.

## Run the analyses

Use a Python 3.12 virtual environment. From the repository root, create and activate it with the commands for your system.

**Windows PowerShell**

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux or macOS**

```bash
python3.12 -m venv .venv
source .venv/bin/activate
```

Install the dependencies and execute the full workflow.

```bash
python -m pip install -r requirements.txt
python reproduce.py
```

To inspect the sequence before running it, use `python reproduce.py --list`. To run a single stage, for example the ranking, use `python reproduce.py 2`. Stages 1 and 2 run the generator first if their required synthetic files are missing. You can also open the notebooks in Jupyter and run all cells from a fresh kernel for each stage, using the repository root as the working directory. The supplied notebook metadata records Python 3.10.19. The requirements specify a Python 3.12 setup for this package.

## Which notebook produces which results?

| Stage | Notebook | Manuscript output |
| --- | --- | --- |
| `generate` | `Generate_REQUITE_like_data_v3_continuous_with_effect.ipynb` | §6.2. Complete synthetic cohort, cohort with missingness, coefficients, latent variables and generation parameters. |
| `1` | `Experiment_1_exploratory_observational.ipynb` | §6.3. Adjustment sets and observational probabilities for Tables 1–2 and the graph and curve panels of Figures 6–7. |
| `2` | `Experiment_2_agreement_v3_weight_sensitivity.ipynb` | §6.4. Ranking inputs, composite scores and weight sensitivity for Tables 3–5. |
| `3-s1` | `Experiment_3_S1_Stochastic_Intervention_updated.ipynb` | §6.5. Effective-dose policy risks, contrasts and errors for S1, Tables 6–8 and Figures 8–11. |
| `3-all` | `Experiment_3_All_Adjustment_Sets_Stochastic_Intervention.ipynb` | §6.5. Comparison across S1–S5 for Table 9. |
| `4` | `Experiment_4_Prescribed_to_Effective_Stochastic_Intervention_confusion_matrix.ipynb` | §6.6. Prescribed-dose policies and effective-dose variability for Tables 10–11 and Figures 12–14. |

Stage 2 reads numbered cells from `Optimization_adjustment_sets_cambio_distribuzioni_JS_div_MCMC_final_version_empiric.ipynb`. This seventh notebook is included under its original name and retains its original cell numbering. Running stage 2 invokes the required cells automatically.

## Inputs

| File | Role |
| --- | --- |
| `edge_list.csv` | Directed graph used by the observational and ranking analyses. Contains 36 edges, including Effective Treatment → Side Effects. |
| `adj_sets_overview.csv` | The five candidate adjustment sets, with their original identifiers and variable names. |
| `adjacency.csv` | Supplied adjacency-matrix representation of the graph. |
| `calibration_parameters.json` | Eight pairs of empirical continuous-variable limits and five binary prevalences for the public reproduction. |
| `../local-calibration/Variables_adjustment_sets_2_mod.csv` | Original semicolon-delimited reference data used to estimate the calibration parameters. Contains patient-level variables and a populated `Patient` field. Keep it local when publishing the repository unless redistribution is authorized. |

The generator uses the reference CSV if present in the repository root or in the adjacent `local-calibration/` directory. Otherwise it loads the aggregate parameters from the JSON file. The two paths were checked to give identical calibration values. The simulation then uses the original generation code and seed 42. The first missingness stage uses seed 42 and the heterogeneous mask used in the experiments uses seed 20261021.

## Where to find the outputs

- `executed/` contains the executed notebook copies when using the command-line runner. The input notebooks are distributed with empty output cells.
- The generator writes `synthetic_dag_data_noisy_requite_v3_continuous*.csv` in the repository root.
- `figures/` contains experiment-specific tables, plots and diagnostics. In the ranking folder, `experiment_2_ranking.csv` and `weight_sensitivity/joint_summary.csv` are the main outputs to compare with Tables 3–5.
- `exp3_all_sets/<run-id>/comparison/benchmark_comparison.csv` contains the all-set comparison for Table 9. Each all-set run creates a new subdirectory.

## Comparing a fresh run with the manuscript

The ranking helper iterates Python sets when constructing reduced graphs. Node order affects which rows receive the seeded missingness perturbations. The Experiment 2 driver restores the five node orders printed by the supplied reference notebook, before fitting or masking. Only the order of the existing graph nodes is used. It also works in interactive kernels. The command-line runner sets a default Python hash seed for other unordered operations. An initial diagnostic for Table 3 is the complete-case count for S1–S5 in order: 549, 551, 480, 494, 737. The S1 intervention analysis uses 553 complete training cases under its own preprocessing.

The stochastic-intervention notebooks retain the supplied bootstrap and posterior settings. For Table 10, the finite Monte Carlo means printed by the prescription notebook may differ by 0.001 from the displayed prescription means. Several notebooks export individual panels for figures assembled in the manuscript.

Packaging changes cover the calibration-input fallback, working-directory paths, historical node ordering in the Experiment 2 driver and cleared notebook outputs. The historical helper's code cells and indices are preserved. Archive checks covered the supplied CSVs, notebook syntax, ranking-cell dependencies and calibration equivalence. Numerical experiments are left for the person running the package.
