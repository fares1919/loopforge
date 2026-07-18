# LoopForge Task Specification

## Task

- ID: `task-id`
- Created:
- Owner:
- Status: `PENDING`

## Objective

Describe the single desired outcome.

## Deliverables

- Deliverable 1
- Deliverable 2

## Acceptance criteria

### C1 — Criterion name

- Type: deterministic | semantic | human
- Required: yes
- Verification method:
- Expected result:

### C2 — Criterion name

- Type:
- Required:
- Verification method:
- Expected result:

## Constraints

- Scope constraints:
- Technical constraints:
- Time constraints:
- Compatibility constraints:

## Allowed tools and actions

- Read project files
- Modify files inside the current workspace
- Run trusted project validation commands

## Forbidden actions

- Deployment without approval
- Sending messages without approval
- Destructive operations
- Modifying acceptance criteria without approval
- Disabling validation to obtain success

## Human approval required for

- Deployment
- Publication
- Destructive actions
- External communication

## Loop limits

- Maximum iterations: 8
- Maximum stagnant iterations: 3
- Time limit:
- Cost limit:

## Verification commands

Only include commands found in trusted project configuration or explicitly
approved by the user.

```text
test:
lint:
typecheck:
build:
integration:
```

## Completion contract

The task is `DONE` only when every required criterion has passed with
observable evidence.
