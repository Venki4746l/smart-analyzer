from datetime import date, datetime
from typing import List, Dict, Any, Optional


def _parse_date(value: Optional[str]) -> Optional[date]:
    if not value:
        return None
    if isinstance(value, date):
        return value
    try:
        return datetime.strptime(value, '%Y-%m-%d').date()
    except Exception:
        try:
            return datetime.fromisoformat(value).date()
        except Exception:
            return None


def detect_cycles(tasks: List[Dict[str, Any]]) -> bool:
    # Build adjacency using ids (index fallback)
    id_map = {}
    for i, t in enumerate(tasks):
        tid = t.get('id', i)
        id_map[tid] = t

    graph = {}
    for i, t in enumerate(tasks):
        tid = t.get('id', i)
        deps = t.get('dependencies') or []
        graph[tid] = deps

    visited = set()
    stack = set()

    def visit(n):
        if n in stack:
            return True
        if n in visited:
            return False
        visited.add(n)
        stack.add(n)
        for nbr in graph.get(n, []):
            if visit(nbr):
                return True
        stack.remove(n)
        return False

    for node in graph:
        if visit(node):
            return True
    return False


def calculate_task_score(task: Dict[str, Any], all_tasks: Optional[List[Dict[str, Any]]] = None,
                         strategy: str = 'smart_balance') -> Dict[str, Any]:
    """Return dict with score and explanation."""
    explanation = []
    score = 0.0

    importance = int(task.get('importance') or 5)
    estimated = int(task.get('estimated_hours') or 1)
    due = _parse_date(task.get('due_date'))
    deps = task.get('dependencies') or []

    today = date.today()

    # Urgency
    if due is None:
        explanation.append('No due date; treated as low urgency')
        days_until = 365
    else:
        days_until = (due - today).days
    if days_until < 0:
        score += 120
        explanation.append('Overdue (high priority)')
    elif days_until <= 1:
        score += 60
        explanation.append('Due within 1 day')
    elif days_until <= 3:
        score += 40
        explanation.append('Due within 3 days')
    elif days_until <= 7:
        score += 15
        explanation.append('Due within a week')
    else:
        explanation.append('Not urgent')

    # Importance
    score += importance * 6
    explanation.append(f'Importance weighted: {importance} * 6')

    # Effort
    if estimated <= 0:
        estimated = 1
    if strategy == 'fastest_wins':
        # favor small tasks strongly
        if estimated <= 2:
            score += 40
            explanation.append('Fast task boost (fastest_wins)')
    else:
        # smart_balance gives modest boost to quick wins
        if estimated <= 2:
            score += 10
            explanation.append('Quick win bonus')
        else:
            # penalize very large tasks slightly
            if estimated >= 8:
                score -= 5
                explanation.append('Large task slight penalty')

    # Dependencies: if other tasks depend on this one, raise priority
    if all_tasks:
        # count how many reference this task by id or title
        tid = task.get('id')
        count = 0
        for t in all_tasks:
            d = t.get('dependencies') or []
            if tid is not None and tid in d:
                count += 1
            elif task.get('title') and task.get('title') in d:
                count += 1
        if count:
            score += (count * 8)
            explanation.append(f'Blocks {count} other task(s)')

    # Strategy tweaks
    if strategy == 'high_impact':
        score += importance * 4  # extra weight
        explanation.append('High impact strategy boost')
    if strategy == 'deadline_driven' and due is not None:
        # add extra urgency weight
        score += max(0, (30 - days_until))
        explanation.append('Deadline driven extra weight')

    # Safety: don't allow negative scores
    score = max(score, 0)

    return {'score': round(score, 2), 'explanation': '; '.join(explanation)}
