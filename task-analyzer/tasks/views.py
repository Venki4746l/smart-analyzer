import json
from django.http import JsonResponse, HttpResponseBadRequest
from django.views.decorators.csrf import csrf_exempt
from .scoring import calculate_task_score, detect_cycles


@csrf_exempt
def analyze(request):
    if request.method != 'POST':
        return HttpResponseBadRequest('POST required')
    try:
        payload = json.loads(request.body.decode('utf-8'))
    except Exception:
        return HttpResponseBadRequest('Invalid JSON')

    # accept either list or object with tasks key
    if isinstance(payload, dict) and 'tasks' in payload:
        tasks = payload['tasks']
    elif isinstance(payload, list):
        tasks = payload
    else:
        return HttpResponseBadRequest('JSON should be a list of tasks or {"tasks": [...]}')

    strategy = payload.get('strategy') if isinstance(payload, dict) else None
    strategy = strategy or request.GET.get('strategy') or 'smart_balance'

    # detect cycles (best-effort): add flag in response
    has_cycles = detect_cycles(tasks)

    scored = []
    for t in tasks:
        res = calculate_task_score(t, all_tasks=tasks, strategy=strategy)
        out = dict(t)
        out.update(res)
        scored.append(out)

    scored_sorted = sorted(scored, key=lambda x: x['score'], reverse=True)
    return JsonResponse({'tasks': scored_sorted, 'strategy': strategy, 'circular_dependencies': has_cycles})


def suggest(request):
    # For convenience allow tasks via query body or sample via GET parameter
    tasks_param = request.GET.get('tasks')
    if tasks_param:
        try:
            tasks = json.loads(tasks_param)
        except Exception:
            return HttpResponseBadRequest('Invalid tasks JSON')
    else:
        # no tasks provided -> return empty
        return JsonResponse({'suggestions': []})

    scored = []
    for t in tasks:
        res = calculate_task_score(t, all_tasks=tasks)
        out = dict(t)
        out.update(res)
        scored.append(out)

    scored_sorted = sorted(scored, key=lambda x: x['score'], reverse=True)
    top3 = scored_sorted[:3]
    suggestions = []
    for t in top3:
        suggestions.append({'title': t.get('title'), 'score': t.get('score'), 'why': t.get('explanation')})

    return JsonResponse({'suggestions': suggestions})
