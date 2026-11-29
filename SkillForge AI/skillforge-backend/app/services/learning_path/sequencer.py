"""Order the skills to learn (SRDS Algorithm 5.5).

1. Targets are the partial and missing skills of the gap report.
2. Missing prerequisites are added recursively: a prerequisite the user doesn't have and that isn't already a
   target becomes a step with added_as_prerequisite = True and prerequisite_for = the skill that needed it.
   It takes the priority of that skill (the highest one, if several need it).
3. Level = length of the longest prerequisite chain inside the set (0 = nothing to learn first).
4. Cycles in the prerequisite data are broken: in each cycle, the dependency on the lowest-priority skill is
   dropped (so that skill no longer holds back the others) and the search continues.
5. Order by level ascending, then priority score descending, then name.
"""

from dataclasses import dataclass


@dataclass
class Target:
    skill_id: str
    skill_name: str
    priority_score: float
    status: str  # partial | missing | prerequisite
    matched_with_skill: str | None = None
    priority: str = "low"


@dataclass
class SequencedSkill:
    skill_id: str
    skill_name: str
    priority_score: float
    priority: str
    level: int
    added_as_prerequisite: bool
    prerequisite_for: str | None
    status: str
    matched_with_skill: str | None = None


def sequence(
    targets: list[Target],
    prerequisites: dict[str, list[str]],
    user_skill_ids: set[str],
    skill_names: dict[str, str],
) -> tuple[list[SequencedSkill], list[tuple[str, str]]]:
    """Return the ordered skills and the prerequisite links that were dropped to break cycles
    (as (skill, prerequisite) pairs)."""
    nodes: dict[str, SequencedSkill] = {
        t.skill_id: SequencedSkill(t.skill_id, t.skill_name, t.priority_score, t.priority, 0, False, None,
                                   t.status, t.matched_with_skill)
        for t in targets
    }

    # Step 2: add missing prerequisites (breadth-first, so the closest dependant names it).
    queue = list(nodes)
    while queue:
        skill_id = queue.pop(0)
        needer = nodes[skill_id]
        for req in prerequisites.get(skill_id, []):
            if req in user_skill_ids:
                continue
            if req not in nodes:
                nodes[req] = SequencedSkill(req, skill_names.get(req, req), needer.priority_score, needer.priority,
                                            0, True, needer.skill_name, "prerequisite")
                queue.append(req)
            elif nodes[req].added_as_prerequisite and needer.priority_score > nodes[req].priority_score:
                nodes[req].priority_score = needer.priority_score  # inherit the highest priority that needs it
                nodes[req].priority = needer.priority

    # Prerequisite links inside the set only.
    edges: dict[str, list[str]] = {
        s: [r for r in prerequisites.get(s, []) if r in nodes and r != s] for s in nodes
    }

    # Step 4: break cycles.
    dropped: list[tuple[str, str]] = []
    while (cycle := _find_cycle(edges)) is not None:
        members = cycle[:-1]
        weakest = min(members, key=lambda s: (nodes[s].priority_score, s))
        dependant = cycle[cycle.index(weakest) - 1] if cycle.index(weakest) > 0 else cycle[-2]
        edges[dependant] = [r for r in edges[dependant] if r != weakest]
        dropped.append((dependant, weakest))

    # Step 3: levels via longest chain (memoised DFS; the graph is acyclic now).
    memo: dict[str, int] = {}

    def level(s: str) -> int:
        if s not in memo:
            memo[s] = 1 + max((level(r) for r in edges[s]), default=-1)
        return memo[s]

    for s in nodes:
        nodes[s].level = level(s)

    ordered = sorted(nodes.values(), key=lambda n: (n.level, -n.priority_score, n.skill_name.lower()))
    return ordered, dropped


def _find_cycle(edges: dict[str, list[str]]) -> list[str] | None:
    """One cycle as [a, b, ..., a] where each node requires the next, or None."""
    WHITE, GREY, BLACK = 0, 1, 2
    colour = dict.fromkeys(edges, WHITE)
    path: list[str] = []

    def visit(n: str) -> list[str] | None:
        colour[n] = GREY
        path.append(n)
        for m in edges[n]:
            if colour[m] == GREY:
                return path[path.index(m):] + [m]
            if colour[m] == WHITE and (found := visit(m)):
                return found
        path.pop()
        colour[n] = BLACK
        return None

    for start in sorted(edges):
        if colour[start] == WHITE and (found := visit(start)):
            return found
    return None
