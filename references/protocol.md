# LoopForge Protocol

## State machine

Allowed transitions:

```text
PENDING → RUNNING
RUNNING → RETRY
RETRY → RUNNING
RUNNING → DONE
RUNNING → NEEDS_HUMAN
RUNNING → BLOCKED
RUNNING → MAX_ITERATIONS
RUNNING → FAILED
NEEDS_HUMAN → RUNNING
BLOCKED → RUNNING
```

Terminal states:

```text
DONE
MAX_ITERATIONS
FAILED
CANCELLED
```

`NEEDS_HUMAN` and `BLOCKED` may be resumed after new information is provided.

## Criterion structure

Each criterion must have:

```json
{
  "id": "C1",
  "description": "All unit tests pass",
  "type": "deterministic",
  "required": true,
  "passed": false,
  "verification": {
    "method": "command",
    "command": "npm test",
    "expected": "exit code 0"
  },
  "evidence": null
}
```

Criterion types:

- `deterministic`: tests, command, schema, count, exact comparison;
- `semantic`: quality, relevance, clarity, design compliance;
- `human`: approval or subjective business decision.

## Evidence rules

Good evidence:

```json
{
  "source": "command",
  "check": "npm test",
  "result": "128 tests passed",
  "exit_code": 0,
  "artifact": ".loopforge/auth/evidence/tests-004.txt",
  "timestamp": "ISO-8601 timestamp"
}
```

Invalid evidence:

- "The implementation looks correct."
- "Tests should pass."
- "I believe the requirement is satisfied."
- fabricated or truncated output hiding a failure.

## Iteration policy

Each iteration must:

1. begin from persisted state;
2. choose one failed criterion or blocker;
3. form a testable hypothesis;
4. perform a bounded action;
5. collect observations;
6. run relevant verification;
7. update every affected criterion;
8. persist evidence and learning;
9. select one state-machine decision.

## Baseline

Before modifications, capture the initial condition when practical.

Examples:

```text
git status --short
test command and result
build command and result
existing lint errors
current API response
current document word count
```

Pre-existing failures must be distinguished from regressions introduced by
the current task.

## Deterministic verifier precedence

Use this precedence:

1. trusted project validation commands;
2. project tests and build tools;
3. schema and static validators;
4. direct observation of the running application;
5. independent semantic reviewer;
6. executor self-review.

A lower-level method must not override a failure from a stronger method
without explicit justification and user approval.

## Semantic verification

For semantic criteria, the verifier should receive:

```text
Objective
Criterion being evaluated
Artifact or result
Relevant constraints
Deterministic evidence
Required response schema
```

Suggested response:

```json
{
  "criterion_id": "C4",
  "passed": false,
  "confidence": 0.84,
  "evidence": [
    "The requested rollback section is absent."
  ],
  "feedback": "Add rollback triggers and the exact recovery procedure."
}
```

The verifier must cite observable parts of the artifact.

## Budget controls

Track when available:

- iteration count;
- elapsed time;
- token usage;
- API cost;
- external API calls;
- files changed.

Stop before exceeding hard limits.

## Approval resumption

When the user approves an action:

1. record the approval and its scope;
2. verify that the proposed action has not materially changed;
3. execute only the approved action;
4. collect evidence;
5. continue verification.

Approval for one action is not blanket approval for later actions.

## Recovery after interruption

On a new session:

1. locate `.loopforge/`;
2. select the relevant task;
3. read `spec.md`;
4. read `state.json`;
5. inspect the last 3 iteration logs;
6. verify that the workspace still matches recorded state;
7. continue from `next_action`.

Do not restart the task from zero unless state is corrupted or the user asks
for a reset.
