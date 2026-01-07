# Known Issues

## Intermittent "Task description must be set" Error

### Symptom
Occasional error during agent execution:
```
ValueError: Task description must be set. Call init_task() first.
```

### Analysis
This error occurs in [`base.py:83`](src/oagi/actor/base.py:83) when `_validate_and_increment_step()` is called before `init_task()` has been invoked, or after the actor state has been reset.

Looking at [`default.py:66-70`](src/oagi/agent/default.py:66-70), the agent creates the actor and immediately calls `init_task()`, so this should not happen under normal circumstances.

### Possible Causes
1. **Actor State Reset**: Something is resetting the actor's `task_description` to `None` mid-execution
2. **Context Manager Issue**: The `async with AsyncActor()` context might be closing prematurely
3. **Race Condition**: If the actor is being accessed from multiple contexts simultaneously
4. **Exception Recovery**: An exception in the flow might leave the actor in an invalid state

### Debugging Steps
To help diagnose this issue, please provide:

1. **When does it occur?**
   - After a specific action type (e.g., wait)?
   - At a specific step number?
   - When rerunning tasks?
   - After an error/exception?

2. **Environment details:**
   - Are you using CLI (`oagi agent run`)?
   - Are you using the server mode?
   - Is the actor being reused across multiple tasks?

3. **Reproduction steps:**
   - Can you consistently reproduce it?
   - What sequence of actions leads to the error?

### Potential Fix (Needs Testing)
Add defensive state checking in [`async_.py`](src/oagi/actor/async_.py:64):

```python
async def step(
    self,
    screenshot: Image | URL | bytes,
    temperature: float | None = None,
) -> Step:
    # Add defensive check
    if not self.task_description:
        logger.error("Actor state invalid - task_description is None")
        logger.error(f"Current step: {self.current_step}, Task ID: {self.task_id}")
        raise ValueError(
            "Task description must be set. Call init_task() first. "
            "This may indicate the actor was reset or used after context exit."
        )
    
    self._validate_and_increment_step()
    # ... rest of method
```

This would provide more diagnostic information when the error occurs.

### Workaround
If you encounter this error:
1. Ensure you're not reusing actor instances across tasks
2. Make sure each `execute()` call creates a fresh agent instance
3. Check for any exception handlers that might be catching and hiding errors

---

## Version 0.13.1 Changes
- Fixed wait action to properly parse millisecond argument
- Previously ignored argument and always used 1.0 second default
