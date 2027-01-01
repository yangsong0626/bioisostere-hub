#!/usr/bin/env python3
"""
Compute RDKit ETKDGv3 + MMFF94 3D conformers and aligned exit-vector coordinates
for all 163 bioisostere pairs.
"""

import numpy as np
from rdkit import Chem
from rdkit.Chem import AllChem


def build_3d_data(frag_smiles: str) -> dict:
    """
    Cap dummy atoms (*, [1*], [2*]) with carbons, embed 3D conformer (ETKDGv3 + MMFF94),
    align exit vector (R1->R2 along X-axis, or R->attached atom along X-axis),
    and return compact heavy-atom coords, bonds, dummy indices, and exit-vector distance.
    """
    mol = Chem.MolFromSmiles(frag_smiles)
    if mol is None:
        return None

    rw = Chem.RWMol(mol)
    dummy_info = []  # list of (idx, isotope)
    for atom in rw.GetAtoms():
        if atom.GetAtomicNum() == 0:
            dummy_info.append((atom.GetIdx(), atom.GetIsotope()))
            atom.SetAtomicNum(6)
            atom.SetIsotope(0)
            # Bracketed dummies ([1*], [2*]) carry noImplicit=True, so without
            # this the cap embeds as a bare carbon radical: AddHs gives it no
            # hydrogens, MMFF94 cannot type it, and the exit-vector geometry is
            # measured on the wrong species. Same bug as cap_fragment() in
            # build_hub.py -- see the comment there.
            atom.SetNoImplicit(False)
            atom.SetNumExplicitHs(0)
    # Sort so [1*] comes before [2*]
    dummy_info.sort(key=lambda x: x[1])
    dummy_idxs = [x[0] for x in dummy_info]

    cm = rw.GetMol()
    try:
        Chem.SanitizeMol(cm)
    except Exception:
        return None

    mh = Chem.AddHs(cm)
    params = AllChem.ETKDGv3()
    params.randomSeed = 42
    res = AllChem.EmbedMolecule(mh, params)
    if res != 0:
        params.useRandomCoords = True
        res = AllChem.EmbedMolecule(mh, params)
    if res != 0:
        return None

    try:
        AllChem.MMFFOptimizeMolecule(mh, maxIters=300)
    except Exception:
        try:
            AllChem.UFFOptimizeMolecule(mh, maxIters=300)
        except Exception:
            pass

    conf = mh.GetConformer()
    n_heavy = cm.GetNumAtoms()
    coords = np.array([list(conf.GetAtomPosition(i)) for i in range(n_heavy)], dtype=float)

    # Align coordinate frame cleanly for 3D overlay
    exit_dist = None
    if len(dummy_idxs) >= 2:
        p1 = coords[dummy_idxs[0]]
        p2 = coords[dummy_idxs[1]]
        mid = 0.5 * (p1 + p2)
        coords = coords - mid
        vec = coords[dummy_idxs[1]] - coords[dummy_idxs[0]]
        dist = float(np.linalg.norm(vec))
        exit_dist = round(dist, 2)
        if dist > 1e-4:
            x_axis = vec / dist
            # Choose orthogonal y_axis using centroid of remaining atoms
            other = [coords[i] for i in range(n_heavy) if i not in dummy_idxs]
            ref = np.mean(other, axis=0) if other else np.array([0.0, 1.0, 0.0])
            y_proj = ref - np.dot(ref, x_axis) * x_axis
            if np.linalg.norm(y_proj) < 1e-4:
                tmp = np.array([0.0, 1.0, 0.0]) if abs(x_axis[1]) < 0.9 else np.array([0.0, 0.0, 1.0])
                y_proj = tmp - np.dot(tmp, x_axis) * x_axis
            y_axis = y_proj / np.linalg.norm(y_proj)
            z_axis = np.cross(x_axis, y_axis)
            rot = np.vstack([x_axis, y_axis, z_axis])
            coords = coords @ rot.T
    elif len(dummy_idxs) == 1:
        p0 = coords[dummy_idxs[0]]
        coords = coords - p0
        # Align R -> neighbor bond along +X axis
        nbrs = [n.GetIdx() for n in cm.GetAtomWithIdx(dummy_idxs[0]).GetNeighbors()]
        if nbrs:
            vec = coords[nbrs[0]] - coords[dummy_idxs[0]]
            nrm = float(np.linalg.norm(vec))
            if nrm > 1e-4:
                x_axis = vec / nrm
                other = [coords[i] for i in range(n_heavy) if i != dummy_idxs[0] and i != nbrs[0]]
                ref = np.mean(other, axis=0) if other else np.array([0.0, 1.0, 0.0])
                y_proj = ref - np.dot(ref, x_axis) * x_axis
                if np.linalg.norm(y_proj) < 1e-4:
                    tmp = np.array([0.0, 1.0, 0.0]) if abs(x_axis[1]) < 0.9 else np.array([0.0, 0.0, 1.0])
                    y_proj = tmp - np.dot(tmp, x_axis) * x_axis
                y_axis = y_proj / np.linalg.norm(y_proj)
                z_axis = np.cross(x_axis, y_axis)
                rot = np.vstack([x_axis, y_axis, z_axis])
                coords = coords @ rot.T
    else:
        coords = coords - np.mean(coords, axis=0)

    atoms = []
    for i in range(n_heavy):
        sym = "R" if i in dummy_idxs else cm.GetAtomWithIdx(i).GetSymbol()
        if i in dummy_idxs and len(dummy_idxs) >= 2:
            sym = f"R{dummy_idxs.index(i) + 1}"
        atoms.append([
            sym,
            round(float(coords[i, 0]), 3),
            round(float(coords[i, 1]), 3),
            round(float(coords[i, 2]), 3),
        ])

    bonds = []
    for b in cm.GetBonds():
        bt = b.GetBondTypeAsDouble()
        order = 2 if bt == 2.0 else (3 if bt == 3.0 else (1.5 if bt == 1.5 else 1))
        bonds.append([b.GetBeginAtomIdx(), b.GetEndAtomIdx(), order])

    return {
        "atoms": atoms,
        "bonds": bonds,
        "dummies": dummy_idxs,
        "exit_dist": exit_dist,
    }
