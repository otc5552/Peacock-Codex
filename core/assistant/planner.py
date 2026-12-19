"""تفكيك الطلبات الكبيرة لخطوات وتنفيذها واحدة واحدة."""
import json
import re

PLAN_PROMPT = """فكّك الطلب ده لخطوات صغيرة قابلة للتنفيذ، كل خطوة حاجة واحدة واضحة.

الطلب:
{request}

رد بـ JSON بس بالشكل ده:
{{"steps": ["خطوة 1", "خطوة 2"], "done_when": "إزاي نعرف إن الشغل خلص"}}

من 2 لـ 6 خطوات. لو الطلب صغير وخطوة واحدة كفاية، ارجع خطوة واحدة.
"""

JSON_BLOCK = re.compile(r"\{.*\}", re.S)


def parse_plan(raw):
    text = str(raw or "")
    match = JSON_BLOCK.search(text)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    raw_steps = data.get("steps")
    if not isinstance(raw_steps, list):
        return None
    steps = [str(step).strip() for step in raw_steps
             if isinstance(step, str) and str(step).strip()][:12]
    if not steps:
        return None
    return {"steps": steps, "done_when": str(data.get("done_when") or "").strip()}


def make_plan(request, provider, model, timeout=120):
    if provider is None:
        # من غير موديل: خطوة واحدة بنفس الطلب بدل ما نكسر
        return {"steps": [str(request).strip()], "done_when": ""}
    raw = provider.generate(PLAN_PROMPT.format(request=request), model, timeout=timeout)
    plan = parse_plan(raw)
    if plan is None:
        plan = {"steps": [str(request).strip()], "done_when": ""}
    return plan


def execute(plan, runner, on_step=None):
    """ينفذ الخطوات بالترتيب، ويرجع نتيجة كل خطوة."""
    results = []
    for index, step in enumerate(plan.get("steps") or [], start=1):
        if on_step:
            on_step(index, step)
        try:
            output = runner(step)
            ok = True
        except Exception as exc:
            output = f"فشلت: {type(exc).__name__}: {exc}"
            ok = False
        results.append({"step": index, "text": step, "ok": ok, "output": str(output)[:1500]})
    return results
