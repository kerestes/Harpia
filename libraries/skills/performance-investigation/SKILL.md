---
name: performance-investigation
description: Investigates observed performance behavior through repeatable workload measurements, bottleneck evidence, and correctness-preserving experiments without inventing budgets.
---

# Performance Investigation

Performance is a measured property of a system under a defined workload and
environment. A slow-looking operation, a profiler flame graph, or a single
benchmark result does not by itself identify a user-impacting problem or prove
that a proposed change will help.

Use this skill when investigating a performance symptom, comparing behavior,
or evaluating a performance hypothesis. It provides an evidence-driven
investigation method; it does not set product latency, throughput, resource,
or cost budgets.

## Frame the question

State the performance question in observable terms:

- What operation or user-visible behavior appears slow, expensive, or unable to
  scale?
- Which workload is relevant: input size, request mix, concurrency, data shape,
  cache state, and duration?
- Which environment matters: hardware, runtime, configuration, dependency
  versions, network, storage, and deployment topology?
- Which metric represents the concern: latency, throughput, CPU, memory,
  allocation/garbage collection, I/O, contention, startup time, or another
  measurable outcome?
- What comparison or decision should the measurement support?

Separate known facts from assumptions. Preserve externally supplied service
levels or budgets as requirements, but do not infer numeric targets, expected
scale, or acceptable regressions when none are specified.

## Reproduce and establish a baseline

- Reproduce the behavior with a representative, documented workload before
  changing the implementation.
- Record environment, runtime/configuration, workload parameters, warm-up,
  cache state, and measurement method so the observation can be repeated.
- Compare like with like. Keep input, data state, configuration, concurrency,
  and environment constant when comparing versions.
- Repeat measurements enough to see variability. Report distributions or
  ranges when individual observations vary; do not treat one favorable run as
  a result.
- Separate cold-start behavior from steady-state behavior. Warm-up, JIT
  compilation, caches, connection pools, and filesystem caches can change
  results.
- Check for measurement interference: background load, shared test machines,
  tracing/profiling overhead, network variability, and benchmark setup cost.
- Preserve baseline results before optimization. A benchmark without a
  comparable baseline cannot establish improvement.

The required repeat count, confidence level, and acceptable variance depend on
the measurement and decision; do not impose universal thresholds.

## Locate the responsible boundary

Move from symptom to evidence before choosing an optimization:

1. Reproduce the end-to-end symptom and identify the slow or resource-intensive
   portion.
2. Decompose the path into relevant boundaries, such as parsing, application
   logic, persistence, serialization, network calls, queue waits, rendering, or
   startup.
3. Use instrumentation or profiling that can distinguish the suspected
   causes. Match the tool to the question: CPU profiling for CPU time, memory
   profiling for allocation/retention, query plans for database work, and
   tracing/timing for end-to-end waits.
4. Distinguish active work from waiting. High wall-clock latency can be caused
   by queueing, locks, network, disk, or downstream service time rather than
   local CPU.
5. Check cardinality and scaling behavior across representative input sizes or
   concurrency levels when the concern is growth, not just one fixed workload.
6. Confirm that instrumentation overhead and sampling limitations do not
   explain the apparent bottleneck.

A hot function, correlated metric, or slow dependency is a lead, not proof of
root cause. Tie the candidate bottleneck to the measured symptom and explain
what evidence could disprove the hypothesis.

## Run controlled optimization experiments

- Form a falsifiable hypothesis that connects a proposed change to the
  observed bottleneck and predicts which metric should change.
- Change one material factor at a time when practical. If several changes are
  necessary, make their individual effects distinguishable.
- Use the same workload and measurement setup as the baseline. Compare
  distributions and relevant resource use, not only the best latency sample.
- Evaluate both the target operation and affected system behavior: throughput,
  tail latency, memory growth, startup, contention, downstream pressure, and
  failure recovery may trade off against one another.
- Retain optimizations only when repeatable evidence supports the expected
  improvement and the added complexity is justified by the measured result.
- Re-test the original end-to-end symptom after a local microbenchmark
  improves. A faster component may not improve the user's actual path.
- If the result is inconclusive, report it as inconclusive. Do not convert an
  unverified intuition into an optimization claim.

## Protect correctness and operational behavior

Performance changes can alter semantics. Check for:

- changed ordering, consistency, freshness, or transaction boundaries caused
  by caching, batching, parallelism, or asynchronous work;
- increased memory use, unbounded buffering, queue growth, or resource
  exhaustion;
- duplicated effects, altered retry behavior, lost cancellation, or reduced
  failure visibility;
- weakened authorization, validation, isolation, or data minimization;
- changed startup/shutdown behavior or overload response;
- measurement code, benchmark fixtures, or profiler output leaking sensitive
  data.

Do not trade correctness, security, availability, or observability for an
unmeasured speedup. If a tradeoff is intended, make its consequences explicit
and tie it to the real requirement.

## Communicate the evidence

A useful performance result records:

- the question, workload, environment, and measured metric;
- the baseline and comparison method;
- commands or instrumentation used and their relevant configuration;
- repeated observations, variability, and measurement limitations;
- the boundary supported by the evidence and the bottleneck hypothesis;
- the change evaluated and its impact on target and secondary metrics;
- correctness, security, and operational checks relevant to the change;
- what remains unknown and whether the hypothesis was supported, rejected, or
  unresolved.

Do not equate synthetic benchmark results with production behavior unless the
workload and environment are representative. Do not state that a system meets
a budget unless that budget exists and the measurement supports the claim.

## Common investigation errors

- Optimizing before reproducing the symptom or capturing a baseline.
- Benchmarking different inputs, data states, runtime versions, or machine
  conditions and attributing the difference to code.
- Reporting only an average when tail behavior or variability matters.
- Treating CPU samples as the cause of an end-to-end latency dominated by
  waiting.
- Using a microbenchmark to claim a whole-system improvement.
- Ignoring setup, warm-up, cache state, profiler overhead, or background load.
- Applying caching, batching, parallelism, or data-structure changes without
  checking memory, consistency, contention, and failure behavior.
- Inventing a latency target, throughput requirement, scale assumption, or
  optimization budget to make a result appear actionable.

## Related skills

- `verification` covers the scope and limits of evidence.
- `testing-strategy` helps select behavioral tests for correctness claims.
- `database-review` and database-specific skills cover query and storage
  behavior when persistence is the suspected boundary.
- `transactions-and-concurrency` covers contention and concurrent state
  changes.
- `queue-processing` covers queue age, throughput, retries, and worker
  delivery behavior when asynchronous processing is involved.
