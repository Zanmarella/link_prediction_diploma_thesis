"""Real graph preparation and fixed-test training-size experiments."""
import gzip
import hashlib
import io
import json
import urllib.request
from pathlib import Path
import numpy as np
from data import GraphData, generate

URL = "https://snap.stanford.edu/data/"


def sample_pairs(adjacency, groups, seed):
    samples = {}
    for split_id, name in enumerate(("train", "validation", "test")):
        positive = np.argwhere((adjacency == 1) & (groups == split_id))
        absent = np.argwhere((adjacency == 0) & (groups == split_id))
        if not len(positive) or len(absent) < len(positive):
            raise ValueError("Insufficient pairs for balanced evaluation")
        rng = np.random.default_rng(np.random.SeedSequence([seed, 202, split_id]))
        negative = absent[rng.choice(len(absent), len(positive), replace=False)]
        samples[name] = (np.concatenate((positive, negative)).astype(np.int64),
                         np.concatenate((np.ones(len(positive)), np.zeros(len(positive)))).astype(np.float32))
    return samples


def retained_training(config, seed, rho, retention):
    base = generate(config, seed, rho)
    if retention == 1:
        return base
    u, v = np.where(np.triu(base.pair_split == 0, 1))
    order = np.random.default_rng(np.random.SeedSequence([seed, 404])).permutation(len(u))
    removed = order[int(retention * len(order)):]
    groups = base.pair_split.copy()
    groups[u[removed], v[removed]] = groups[v[removed], u[removed]] = -1
    samples = sample_pairs(base.adjacency, groups, seed)
    # Reuse exactly the same validation/test pairs at every retained size.
    samples['validation'] = base.samples['validation']
    samples['test'] = base.samples['test']
    return GraphData(base.features, base.roles, base.adjacency, groups, samples)


def load_email(root, seed):
    folder = Path(root) / "data/email_eu_core"
    folder.mkdir(parents=True, exist_ok=True)
    manifest_path = folder / 'source.json'
    expected = json.loads(manifest_path.read_text())['sha256'] if manifest_path.exists() else {}
    hashes = {}
    arrays = []
    for name in ('email-Eu-core.txt.gz', 'email-Eu-core-department-labels.txt.gz'):
        path = folder / name
        if not path.exists():
            path.write_bytes(urllib.request.urlopen(URL + name, timeout=60).read())
        content = path.read_bytes()
        hashes[name] = hashlib.sha256(content).hexdigest()
        if name in expected and hashes[name] != expected[name]:
            raise ValueError('Dataset checksum mismatch: ' + name)
        arrays.append(np.loadtxt(io.BytesIO(gzip.decompress(content)), dtype=np.int64))
    edges, labels = arrays
    n = int(max(edges.max(), labels[:, 0].max())) + 1
    adjacency = np.zeros((n, n), dtype=np.float32)
    adjacency[edges[:, 0], edges[:, 1]] = 1
    raw_edges = int(adjacency.sum())
    np.fill_diagonal(adjacency, 0)
    roles = np.empty(n, dtype=np.int64)
    roles[labels[:, 0]] = labels[:, 1]
    features = np.eye(int(roles.max()) + 1, dtype=np.float32)[roles]
    u, v = np.triu_indices(n, 1)
    order = np.random.default_rng(np.random.SeedSequence([seed, 505])).permutation(len(u))
    group = np.empty(len(u), dtype=np.int8)
    for k, idx in enumerate(np.split(order, [int(.8 * len(u)), int(.9 * len(u))])):
        group[idx] = k
    groups = np.full((n, n), -1, dtype=np.int8)
    groups[u, v] = groups[v, u] = group
    info = dict(source='https://snap.stanford.edu/data/email-Eu-core.html', sha256=hashes,
                nodes=n, raw_edges=raw_edges, edges_without_self_loops=int(adjacency.sum()),
                removed_self_loops=raw_edges-int(adjacency.sum()), departments=int(roles.max())+1,
                reciprocal_edge_fraction=float((adjacency * adjacency.T).sum() / adjacency.sum()))
    manifest_path.write_text(json.dumps(info, indent=2) + '\n')
    return GraphData(features, roles, adjacency, groups, sample_pairs(adjacency, groups, seed))
