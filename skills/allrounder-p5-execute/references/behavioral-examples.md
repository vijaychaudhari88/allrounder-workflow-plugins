# Behavioral Examples: Four Failure Modes

Worked ❌/✅ pairs for the four behavioral principles enforced in Phase 5 (and audited in Phase 7). Distilled from `multica-ai/andrej-karpathy-skills` (registry #34), rewritten with original examples.

Use these when reviewing a diff or when deciding how much to build.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

### ❌ Picks an interpretation silently

User: "Add caching to the dashboard endpoint."

```python
CACHE = {}

def get_dashboard(user_id):
    if user_id in CACHE:
        return CACHE[user_id]
    data = build_dashboard(user_id)
    CACHE[user_id] = data
    return data
```

Problems: no invalidation strategy, unbounded memory, per-process cache that breaks with multiple workers, assumes "caching" means in-memory dict.

### ✅ States assumptions, asks one focused question

```
Before implementing, three assumptions to confirm:

1. Scope: cache per user, or per dashboard filter combination?
2. Freshness: how stale may data be? (drives TTL vs explicit invalidation)
3. Deployment: single process or multiple workers? (dict vs shared store)

If staleness of ~60s is fine and you run one worker, the smallest change
is a TTL dict. If not, we need a shared cache. Which applies?
```

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

### ❌ Builds a framework for one caller

User: "Retry the upload once if it fails."

```python
class RetryPolicy(ABC):
    @abstractmethod
    def should_retry(self, attempt: int, exc: Exception) -> bool: ...

class ExponentialBackoff(RetryPolicy):
    def __init__(self, base=1.0, cap=30.0, jitter=True): ...
    def should_retry(self, attempt, exc): ...

class RetryExecutor:
    def __init__(self, policy, max_attempts=3, on_retry=None): ...
    def run(self, fn, *args, **kwargs): ...
```

### ✅ One loop at the call site

```python
for attempt in range(2):
    try:
        upload(path)
        break
    except OSError:
        if attempt == 1:
            raise
```

Add a policy object when a second caller needs a different policy.

**The test:** Would a senior engineer call this overcomplicated? If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

### ❌ Fixes a null check, reformats the file

User: "Fix the crash when `settings` is None."

```diff
- def load(settings):
-     host = settings["host"]
+ def load(settings: dict) -> str:
+     """Load settings."""
+     if settings is None:
+         settings = {}
+     host = settings.get("host", "localhost")
+     port = settings.get("port", 8080)
      return host
```

Problems: added a type hint, docstring, and an unrelated default port; changed dict access style everywhere instead of only guarding the crash.

### ✅ Only the crashing line changes

```diff
  def load(settings):
+     if settings is None:
+         settings = {}
      host = settings["host"]
      return host
```

**The test:** Every changed line traces directly to the request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

### ❌ Vague plan, no verification

User: "Make the export faster."

```
I will profile the export, optimize the query, and add indexes.
```

No target, no measurement, no way to know when to stop.

### ✅ Converted into a verifiable goal

```
Goal: export of 10k rows under 2s (currently ~14s).

1. Add a timing test with a 10k-row fixture → verify: test records ~14s
2. Remove the N+1 query → verify: same test under 4s
3. Add the composite index → verify: same test under 2s
4. Full suite → verify: green, no behavior change
```

Each step has a check; the loop ends when the check passes.

**The test:** Can I name the command that proves this is done?

## Anti-Pattern → Fix Summary

| Principle | Anti-pattern | Fix |
|---|---|---|
| Think Before Coding | Assumes format, scope, or fields silently | List assumptions, ask one focused question |
| Simplicity First | Abstraction for a single caller | Inline it until a second caller exists |
| Surgical Changes | Reformats or "improves" adjacent code | Change only lines that trace to the request |
| Goal-Driven Execution | "Review and improve" with no target | Name a failing check first, iterate until green |

**Timing is the point:** the overengineered versions are not wrong patterns, they are applied too early. Complexity added before it is needed costs more than it saves.
