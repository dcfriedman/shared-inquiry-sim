"""Networks used in the design (v1.4 §3, Networks). Every graph has N nodes.

Each function returns an N x N 0/1 adjacency matrix WITH self-loops, so that
"what agent i takes in" = sum over j of A[i, j] * (what agent j produced),
which automatically includes the agent's own result.
"""
import numpy as np
import networkx as nx


def _with_self_loops(G, N):
    A = nx.to_numpy_array(G, nodelist=range(N), dtype=float)
    np.fill_diagonal(A, 1.0)
    return A


def empty(N=15, seed=None):
    """Isolated ensemble: nobody sees anybody (v1.4 adds this as the reference)."""
    return np.eye(N)


def cycle(N=15, seed=None):
    return _with_self_loops(nx.cycle_graph(N), N)


def complete(N=15, seed=None):
    return _with_self_loops(nx.complete_graph(N), N)


def random_regular(N=15, k=4, seed=None):
    """Random graph with mean degree k. We use a connected random k-regular graph
    when N*k is even, otherwise a connected Erdos-Renyi graph with mean degree k."""
    rng = np.random.default_rng(seed)
    for _ in range(1000):
        s = int(rng.integers(1 << 30))
        if (N * k) % 2 == 0:
            G = nx.random_regular_graph(k, N, seed=s)
        else:
            G = nx.gnp_random_graph(N, k / (N - 1), seed=s)
        if nx.is_connected(G):
            return _with_self_loops(G, N)
    raise RuntimeError("could not draw a connected graph")


def tight_teams(N=15, teams=3, seed=None):
    """Three cliques of five joined in a ring by single bridges (mean degree about 4.4)."""
    size = N // teams
    G = nx.Graph()
    G.add_nodes_from(range(N))
    for t in range(teams):
        members = range(t * size, (t + 1) * size)
        G.add_edges_from((a, b) for a in members for b in members if a < b)
    for t in range(teams):
        a = t * size + size - 1            # last member of team t
        b = ((t + 1) % teams) * size       # first member of team t+1
        G.add_edge(a, b)
    return _with_self_loops(G, N)


GRAPHS = {
    "empty": empty,
    "cycle": cycle,
    "random4": lambda N=15, seed=None: random_regular(N, 4, seed),
    "random8": lambda N=15, seed=None: random_regular(N, 8, seed),
    "teams": tight_teams,
    "complete": complete,
}


def mean_degree(A):
    return float((A.sum() - np.trace(A)) / A.shape[0])
