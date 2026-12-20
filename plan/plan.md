# Chemical-Engineering AI Harness Roadmap

## Target architecture

```text
Engineering task

→ task schema

→ context builder

→ tool selector

→ validated tool call

→ solver/simulator

→ unit and physics checks

→ result

→ evaluation

→ reproducible trace
```

Build the deterministic engineering layer before making the system agentic.

## Phase 0 — Project foundation

**Objective:** Define stable interfaces and reproducible records.

Build:

- `Task`

- `Tool`

- `ToolCall`

- `ToolResult`

- `ValidationReport`

- `EvaluationResult`

- `RunRecord`

Use:

- Python

- Pydantic or equivalent schema validation

- JSONL initially

- SQLite for indexed run records

- Git

Learn:

- Typed schemas

- API contracts

- Basic testing

- Requirements and acceptance criteria

Complete when:

- A task can be serialized, validated, executed, and recorded.

- Invalid fields, missing values, and unsupported units fail clearly.

Do not build yet:

- RAG

- MCP

- Aspen/Ansys

- Autonomous agents

- Web UI

---

## Phase 1 — Deterministic chemical-engineering tools

**Objective:** Create reliable tools that solve a narrow domain.

Initial domain:

- Steady-state material balances

- Simple energy balances

- Mixing and splitting

- Simple irreversible reactions

- CSTR/PFR calculations

- Heater/cooler duty

Build:

- Mixer solver

- Splitter solver

- Simple reactor solver

- Energy-balance solver

- Equation solver

- Unit conversion layer

Use:

- NumPy

- SymPy

- SciPy

- Pint or another unit library

Learn through implementation:

- Scientific Python

- Root finding

- Residuals

- Unit-aware calculations

- Numerical tolerances

Tests:

- Hand-calculated reference cases

- Zero-flow cases

- Missing inputs

- Wrong units

- Negative or impossible values

- Multiple valid numerical roots

Complete when:

- Every tool returns values, units, assumptions, residuals, and structured errors.

---

## Phase 2 — Validation and scientific correctness

**Objective:** Prevent mathematically valid but physically invalid results.

Build validators for:

- Dimensional consistency

- Mass conservation

- Energy conservation

- Nonnegative flowrates

- Valid temperature and pressure ranges

- Conversion bounds

- Solver residuals

- Specified constraints

- Assumption consistency

Each result should contain:

```text
calculation_result

units

residuals

constraints_checked

warnings

errors

assumptions
```

Learn:

- Verification versus validation

- Conservation residuals

- Physical plausibility

- Numerical conditioning

- Error categorization

Complete when:

- A converged solution with negative pressure, violated balances, or invalid units is rejected.

Do not build yet:

- General-purpose AI judgment of correctness

- Complex thermodynamic validation

- CFD validation

---

## Phase 3 — Execution and observability

**Objective:** Make every tool call reproducible and debuggable.

Build:

- Tool registry

- Execution runner

- Timeouts

- Structured logs

- Input/output capture

- Tool version tracking

- Environment metadata

- Replay command

- Failure classification

Record:

- Task ID and hash

- Model version

- Prompt/context version

- Tool name and version

- Tool inputs

- Tool outputs

- Validation results

- Runtime

- Errors

- Random seeds

- Software environment

Learn:

- Subprocess handling

- Logging

- Basic architecture

- Reproducibility

- Unit and integration testing

Complete when:

- A run can be replayed from its stored record.

- Tool failures do not silently become successful results.

---

## Phase 4 — Benchmark and evaluator

**Objective:** Measure model and tool performance scientifically.

Start with 50–100 tasks generated from a small number of templates.

Task categories:

- Direct numerical problems

- Missing-data problems

- Unit-conversion problems

- Ambiguous-assumption problems

- Constraint-violation problems

- Solver-failure problems

- Physically impossible problems

Evaluate:

- Numerical accuracy

- Unit correctness

- Conservation residual

- Constraint satisfaction

- Tool-selection accuracy

- Error handling

- Assumption quality

- Trace completeness

- Reproducibility

Use:

- Versioned JSONL

- Hidden test parameters

- Deterministic reference solvers

- Automated grading

- Human review for ambiguous cases

Complete when:

- Two model/tool configurations can be compared reproducibly.

- Test data is isolated from development data.

- Failures receive categories, not just “wrong answer.”

Do not build yet:

- Public leaderboard

- Thousands of tasks

- Reinforcement-learning rewards

---

## Phase 5 — Context engineering and tool-use agent

**Objective:** Allow an AI model to use the deterministic tools reliably.

Context engineering is required here. It should control:

- Task interpretation

- Known values and units

- Assumptions

- Available tools

- Tool-selection rules

- Previous tool results

- Validation feedback

- Required output format

Build:

- Context builder

- Tool descriptions

- Structured tool calls

- Argument validation

- Retry limits

- Clarification handling

- Agent trace

- Model baseline evaluator

Start with a rule-based selector, then add an LLM selector.

Learn:

- Function calling

- Structured outputs

- Prompt/version management

- Tool-call validation

- Agent state

- Failure recovery

Use evaluation tests for every context or prompt change; structured instructions, examples, and versioned prompts are recommended for reliable tool workflows. [OpenAI prompt-engineering guidance](https://developers.openai.com/api/docs/guides/prompt-engineering)

Complete when:

- The model selects the correct tool for supported tasks.

- It refuses unsupported tasks.

- It does not override validator failures.

- Every call is replayable.

Do not build yet:

- Multi-agent planning

- Long autonomous loops

- Model-generated arbitrary code execution

---

## Phase 6 — Retrieval-augmented engineering knowledge

**Objective:** Give the model access to controlled technical references.

RAG is not needed for the first balance solver. Add it when the harness must use:

- Property correlations

- Equipment manuals

- Engineering standards

- Thermodynamic model documentation

- Validity ranges

- Internal procedures

- Literature references

Build:

- Curated document collection

- Metadata and versioning

- Retrieval component

- Citation/source tracking

- Retrieval-quality evaluation

- “No relevant source found” behavior

Start with:

- Explicit document selection

- Search over small structured collections

- Tables and metadata

Add vector search only when the collection becomes too large for simpler retrieval.

Complete when:

- Retrieved sources are relevant, versioned, and traceable.

- The model distinguishes retrieved facts from calculated results.

- Retrieval failures are visible.

Do not use RAG for calculations that deterministic tools can perform directly.

---

## Phase 7 — MCP tool layer

**Objective:** Standardize access to tools and data sources.

MCP should come after your tool interfaces are stable.

Expose through MCP:

- Equation solver

- Balance solver

- Property service

- Benchmark evaluator

- Documentation search

- Simulation adapters

MCP provides a common tool/data interface. It does not replace:

- Unit validation

- Physical validation

- Authentication

- Sandboxing

- Logging

- Benchmark design

Learn:

- MCP servers and clients

- Tool/resource schemas

- Authentication

- Remote execution

- Compatibility testing

Complete when:

- The same tool works through both the local interface and MCP.

- MCP calls produce identical validation and trace records.

Do not build yet:

- Many remote servers

- Public MCP access

- Untrusted third-party tools

---

## Phase 8 — External engineering software

Add one platform at a time.

### First: MATLAB

Build:

- MATLAB adapter

- Input translator

- Output parser

- Error and timeout handling

- Version metadata

- Mock simulator for testing

This is the best first external integration because you already have intermediate MATLAB knowledge.

### Then: Aspen Plus or HYSYS

New requirements:

- Commercial license

- Windows or compatible execution environment

- COM/API automation

- Flowsheet state management

- Property-method configuration

- Convergence diagnostics

- Version-specific adapters

Do not make Aspen the foundation of the harness. Make it a plugin behind the stable tool contract.

### Later: Ansys

New requirements:

- Meshing

- PDE and multiphysics knowledge

- HPC or high-performance execution

- Large result files

- More difficult verification and validation

- Licensed desktop or cluster infrastructure

Ansys should come after the harness can reliably manage simpler simulations.

---

## Phase 9 — Advanced engineering capabilities

Add only after the previous phases are stable:

- Thermodynamic property databases

- VLE and flash calculations

- Transport correlations

- Dynamic models

- Process control

- Parameter estimation

- Optimization

- Process design

- Multi-step planning

- Interactive simulation workflows

Each new capability must include:

1. Deterministic reference implementation

2. Unit and physical validators

3. Curated benchmark tasks

4. Failure categories

5. Reproducible tool adapter

6. Human review for ambiguous outputs

---

## Phase 10 — Research and industrial deployment

Only after the benchmark and execution layer are trustworthy:

- Reinforcement learning

- Agent training

- Public datasets

- Leaderboards

- Multi-user services

- Access control

- Secrets management

- Network isolation

- Audit trails

- Industrial deployment

- Safety review

- Incident response

## MVP definition

Your first useful version should be:

- Python-only

- Single-unit chemical-engineering tasks

- Four to six deterministic tools

- Unit-aware

- Physically validated

- Tool-call logged

- Benchmarkable

- Replayable

- Able to reject invalid or unsupported tasks

The first implementation sequence should be:

1. Define schemas.

2. Implement one mixer or reactor solver.

3. Add units.

4. Add conservation and plausibility checks.

5. Add tests.

6. Add logging and replay.

7. Build a small benchmark.

8. Add model-based tool selection.

9. Add RAG only when reference knowledge becomes necessary.

10. Add MCP only when multiple tools or remote integrations justify it.
