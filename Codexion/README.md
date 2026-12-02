*This project has been created as part of the 42 curriculum by fida-sil.*

# *Codexion*

## Description

Codexion is a C concurrency simulation in which coder threads compete for USB
dongles needed to compile. It models alternating compile, debug, and refactor
phases, while enforcing cooldowns and FIFO or Earliest Deadline First (EDF)
arbitration. A monitor stops the simulation when a coder burns out or every
coder reaches the required compile count.

## Instructions

Build with `make`; remove generated files with `make clean` or `make fclean`.

Run the program with exactly eight arguments:

```text
./codexion number_of_coders time_to_burnout time_to_compile time_to_debug \
time_to_refactor number_of_compiles_required dongle_cooldown scheduler
```

All numeric arguments must be positive decimal integers, except cooldown,
which may be zero. The scheduler must be exactly `fifo` or `edf`.

## Resources

- The Codexion project subject (version 1.5).
- POSIX Threads documentation: `pthread_mutex_*` and `pthread_cond_*`.
- Linux manual pages: `pthread_create(3)`, `pthread_cond_wait(3)`,
  `clock_gettime(2)`, and `usleep(3)`.
- AI assistance: Copilot was used to interpret the requirements, draft and
  review implementation structure, and prepare documentation. The project
  author must review, test, understand, and take responsibility for all code
  before submission, and should also seek peer review as required by the
  subject's AI guidance.

## Blocking cases handled

- **Coffman's conditions and deadlock:** dongles are mutually exclusive
  resources and are not preempted during compilation. A coder never holds one
  dongle while waiting for another: it claims both together only when both are
  available, eliminating hold-and-wait. Dongle mutexes are locked in ascending
  index order, preventing circular wait. The one-coder case waits with its
  single dongle until the monitor stops the simulation.
- **Fairness and starvation:** each dongle maintains its own binary min-heap.
  FIFO requests are ordered by arrival sequence; EDF requests use the coder's
  last compile start plus the burnout limit, with deterministic tie-breaking.
  A request keeps its place even while its other dongle is unavailable; a pair
  is claimed only when its coder heads both queues and both dongles are ready.
- **Cooldown:** a released dongle is not granted until its cooldown deadline.
  Single-dongle waiters sleep until the cooldown deadline; pair waiters use a
  timed wait capped at 1 ms and recheck queue priority and simulation state.
- **Burnout precision:** a monitor checks coder deadlines at 1 ms intervals
  and records a burnout while serializing the final log line.
- **Log interleaving:** a logging mutex serializes complete messages, and the
  stop state is checked under its mutex before a regular message is printed.

## Thread synchronization mechanisms

Each dongle has a `pthread_mutex_t` protecting ownership, cooldown, request
sequence, and its priority queue. Pair requests are recorded in both dongle
heaps with one shared arrival sequence. FIFO uses that sequence; EDF orders by
deadline, then shared arrival sequence, giving a consistent total order across
both queues. A higher-priority request is not bypassed merely because its
other dongle is unavailable. A coder claims its pair only when it heads both
queues and both dongles are free and cooled down.

Pair waiters hold no dongle while waiting. They use a timed condition-variable
wait capped at 1 ms, then recheck queue priority, availability, and simulation
state. The single-coder stop broadcast holds its dongle mutex; multi-coder
pair waiters rely on timed rechecks rather than broadcasts. There is no
separate custom event mechanism. Pair checks lock all dongles in ascending
index order and claim both atomically. Coder state (compile count, last
compile start, and completion) is protected by a per-coder mutex, allowing the
monitor to read these fields without data races.

The simulation stop flag has its own mutex. The log mutex is always acquired
before the stop mutex when emitting a message; burnout uses the same order,
sets the stop flag, and prints the final line atomically with respect to other
logs. Dongle pair acquisition uses ascending-index lock ordering and never
holds one dongle while waiting for another. Condition-variable waits release
their associated mutex while sleeping and recheck predicates after waking.
