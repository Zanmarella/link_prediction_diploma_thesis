# Email-Eu-core

Source: [Stanford Network Analysis Project](https://snap.stanford.edu/data/email-Eu-core.html).

An edge u → v records at least one email from u to v within an anonymized European research institution. The source supplies department memberships as node metadata. The experiment uses these memberships as 42 one-hot input features, never as prediction targets.

The raw edge file contains 1,005 vertices and 25,571 edges. The loader removes 642 self-loops, leaving 24,929 directed edges. Both orientations may exist between a pair. The experiment predicts static missing links, without using timestamps.

The two original compressed files are retained with source URLs and SHA-256 checksums in `source.json`. `code/study_data.py` verifies their checksums and downloads missing copies from the source. It partitions unordered pairs before constructing the training adjacency. No validation or test edge enters message passing.

Dataset citation supplied by SNAP: Hao Yin, Austin R. Benson, Jure Leskovec and David F. Gleich, “Local Higher-order Graph Clustering”, KDD 2017.
