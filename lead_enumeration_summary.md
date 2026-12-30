# 先导化合物生物电子等排体枚举报告（Lead Enumeration Demo）

以下两个案例均使用 `medchem-bioisostere`（RDKit 反应 SMARTS 引擎）自动枚举，并计算了相对于母体化合物的理化性质差值（Δ 值）。

## 布洛芬（Ibuprofen）— 羧酸 + 苯环 + 异丁基优化
- **母体 SMILES**：`CC(C)Cc1ccc(C(C)C(=O)O)cc1`
- **母体性质**：MW = 206.28 | cLogP = 3.07 | TPSA = 37.3 | HBD = 1 | HBA = 1 | Fsp³ = 0.462 | QED = 0.822
- **说明**：经典非甾体抗炎药，同时命中羧酸（acid）、连接子（linker）与逃离平面（flatland：对位苯环→1,3-BCP、异丙基→环丙基）三大类规则。

| 编号 | 类别 | 替换规则 | cLogP (Δ) | TPSA (Δ) | Fsp³ (Δ) | QED | 候选 SMILES | 药化逻辑 |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `IBUPROFEN-01` | `acid` | carboxylic_acid → tetrazole | 2.55 (-0.52) | 54.46 (+17.2) | 0.462 (+0.000) | 0.878 | `CC(C)Cc1ccc(C(C)c2nn[nH]n2)cc1` | Preserve pKa (~4.9) while improving permeability and avoiding acyl-glucuronidation |
| `IBUPROFEN-02` | `acid` | carboxylic_acid → methyl_acylsulfonamide | 2.06 (-1.01) | 63.24 (+25.9) | 0.5 (+0.038) | 0.899 | `CC(C)Cc1ccc(C(C)C(=O)NS(C)(=O)=O)cc1` | Maintain acidic H-bond donor/acceptor array with higher lipophilicity and cell permeability |
| `IBUPROFEN-03` | `acid` | carboxylic_acid → oxadiazolone | 2.71 (-0.36) | 58.89 (+21.6) | 0.429 (-0.033) | 0.902 | `CC(C)Cc1ccc(C(C)c2noc(=O)[nH]2)cc1` | Planar acidic heterocycle bioisostere (~pKa 6) for improved oral absorption |
| `IBUPROFEN-04` | `acid` | carboxylic_acid → hydroxamic_acid | 2.49 (-0.58) | 49.33 (+12.0) | 0.462 (+0.000) | 0.606 | `CC(C)Cc1ccc(C(C)C(=O)NO)cc1` | Bidentate metal-chelating acid replacement |
| `IBUPROFEN-05` | `linker` | acyclic_methylene → acyclic_gem_difluoro | 3.62 (+0.55) | 37.3 (+0.0) | 0.462 (+0.000) | 0.875 | `CC(C(=O)O)c1ccc(C(F)(F)C(C)C)cc1` | Block oxidative C-H metabolism and lower adjacent amine pKa |
| `IBUPROFEN-06` | `flatland` | isopropyl → cyclopropyl | 2.83 (-0.24) | 37.3 (+0.0) | 0.462 (+0.000) | 0.818 | `CC(C(=O)O)c1ccc(CC2CC2)cc1` | Rigidify branched alkyl, reduce metabolic susceptibility, lower MW by 2 Da |
| `IBUPROFEN-07` | `flatland` | para_phenylene → 1_3_bcp_linker | 2.92 (-0.15) | 37.3 (+0.0) | 0.917 (+0.455) | 0.75 | `CC(C)CC12CC(C(C)C(=O)O)(C1)C2` | Escape from flatland: linear 1,4-phenylene mimic that boosts Fsp3 and solubility |

## 芳基酰胺先导物（4-MeO-N-(4-Cl-Ph)benzamide）— 酰胺 + 卤素 + 苯环优化
- **母体 SMILES**：`COc1ccc(C(=O)Nc2ccc(Cl)cc2)cc1`
- **母体性质**：MW = 261.71 | cLogP = 3.6 | TPSA = 38.33 | HBD = 1 | HBA = 2 | Fsp³ = 0.071 | QED = 0.917
- **说明**：典型小分子激酶/受体先导骨架，覆盖仲酰胺（amide）、卤素与甲氧基（halogen）及对位苯环（flatland）共 15 个生物电子等排体。

| 编号 | 类别 | 替换规则 | cLogP (Δ) | TPSA (Δ) | Fsp³ (Δ) | QED | 候选 SMILES | 药化逻辑 |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `AMIDE_LEAD-01` | `halogen` | chloro → fluoro | 3.09 (-0.51) | 38.33 (+0.0) | 0.071 (+0.000) | 0.902 | `COc1ccc(C(=O)Nc2ccc(F)cc2)cc1` | Tune lipophilicity, halogen-bond potential, and steric fit |
| `AMIDE_LEAD-02` | `halogen` | chloro → bromo | 3.71 (+0.11) | 38.33 (+0.0) | 0.071 (+0.000) | 0.939 | `COc1ccc(C(=O)Nc2ccc(Br)cc2)cc1` | Probe halogen-bonding and lipophilic sub-pocket fill |
| `AMIDE_LEAD-03` | `halogen` | chloro → cyano | 2.82 (-0.78) | 62.12 (+23.8) | 0.067 (-0.004) | 0.913 | `COc1ccc(C(=O)Nc2ccc(C#N)cc2)cc1` | Lower cLogP while maintaining electron-withdrawing effect and linear vector |
| `AMIDE_LEAD-04` | `halogen` | chloro → trifluoromethyl | 3.97 (+0.37) | 38.33 (+0.0) | 0.133 (+0.062) | 0.93 | `COc1ccc(C(=O)Nc2ccc(C(F)(F)F)cc2)cc1` | Increase metabolic stability and lipophilic steric bulk |
| `AMIDE_LEAD-05` | `halogen` | methoxy → trifluoromethoxy | 4.49 (+0.89) | 38.33 (+0.0) | 0.071 (+0.000) | 0.906 | `O=C(Nc1ccc(Cl)cc1)c1ccc(OC(F)(F)F)cc1` | Block O-demethylation and prefer out-of-plane conformation |
| `AMIDE_LEAD-06` | `halogen` | methoxy → difluoromethoxy | 4.19 (+0.59) | 38.33 (+0.0) | 0.071 (+0.000) | 0.919 | `O=C(Nc1ccc(Cl)cc1)c1ccc(OC(F)F)cc1` | Introduce weak H-bond donor and reduce metabolic O-dealkylation |
| `AMIDE_LEAD-07` | `amide` | secondary_amide → ester | 3.57 (-0.03) | 35.53 (-2.8) | 0.071 (+0.000) | 0.627 | `COc1ccc(C(=O)Oc2ccc(Cl)cc2)cc1` | Eliminate plasma esterase liability and add H-bond donor |
| `AMIDE_LEAD-08` | `amide` | secondary_amide → reverse_amide | 3.6 (+0.00) | 38.33 (+0.0) | 0.071 (+0.000) | 0.917 | `COc1ccc(NC(=O)c2ccc(Cl)cc2)cc1` | Invert dipole and HBD/HBA vector for selectivity or IP novelty |
| `AMIDE_LEAD-09` | `amide` | secondary_amide → 1_2_3_triazole | 3.6 (+0.00) | 39.94 (+1.6) | 0.067 (-0.004) | 0.738 | `COc1ccc(-c2cn(-c3ccc(Cl)cc3)nn2)cc1` | Protease-resistant rigid trans-amide mimic via click chemistry |
| `AMIDE_LEAD-10` | `amide` | secondary_amide → 1_2_4_oxadiazole | 4.07 (+0.47) | 48.15 (+9.8) | 0.067 (-0.004) | 0.728 | `COc1ccc(-c2noc(-c3ccc(Cl)cc3)n2)cc1` | Remove HBD to boost CNS/cell permeability while keeping HBA geometry |
| `AMIDE_LEAD-11` | `amide` | secondary_amide → secondary_sulfonamide | 3.15 (-0.45) | 55.4 (+17.1) | 0.077 (+0.006) | 0.943 | `COc1ccc(S(=O)(=O)Nc2ccc(Cl)cc2)cc1` | Shift planar geometry to tetrahedral and increase NH acidity |
| `AMIDE_LEAD-12` | `linker` | ether → thioether | 4.31 (+0.71) | 29.1 (-9.2) | 0.071 (+0.000) | 0.847 | `CSc1ccc(C(=O)Nc2ccc(Cl)cc2)cc1` | Adjust bond angle (~110 to ~100 deg) and lipophilicity |
| `AMIDE_LEAD-13` | `linker` | ether → secondary_amine | 3.63 (+0.03) | 41.13 (+2.8) | 0.071 (+0.000) | 0.885 | `CNc1ccc(C(=O)Nc2ccc(Cl)cc2)cc1` | Introduce H-bond donor and basicity or lower TPSA/HBD in reverse |
| `AMIDE_LEAD-14` | `flatland` | para_phenylene → 1_3_bcp_linker | 2.85 (-0.75) | 38.33 (+0.0) | 0.462 (+0.391) | 0.897 | `COC12CC(C(=O)Nc3ccc(Cl)cc3)(C1)C2` | Escape from flatland: linear 1,4-phenylene mimic that boosts Fsp3 and solubility |
| `AMIDE_LEAD-15` | `flatland` | para_phenylene → 1_3_bcp_linker | 2.34 (-1.26) | 38.33 (+0.0) | 0.462 (+0.391) | 0.838 | `COc1ccc(C(=O)NC23CC(Cl)(C2)C3)cc1` | Escape from flatland: linear 1,4-phenylene mimic that boosts Fsp3 and solubility |
