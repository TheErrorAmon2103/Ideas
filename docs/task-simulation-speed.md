# Task spec: make the tissue simulations faster

Self-contained performance work on an existing Python codebase. No cardiac background needed.

## Getting it running

```bash
git clone <repo url> && cd <repo>
./setup.sh
pytest tests/          # ~1 min — confirm this passes BEFORE changing anything
```

`setup.sh` installs SUNDIALS (the ODE solver) and an OpenCL runtime, then makes a `.venv`.

**It is written for Debian/Ubuntu and uses `apt-get`.** On other systems:

- **macOS:** `brew install sundials pocl`, then run the `python3 -m venv .venv` and `pip install`
  lines from `setup.sh` by hand. macOS has its own OpenCL, but PoCL is more reliable here.
- **Windows:** use WSL2 with Ubuntu and run `setup.sh` inside it. Native Windows is not worth the
  fight.
- **Either way**, check it worked: `.venv/bin/python -m myokit system` should report Sundials
  found, and `.venv/bin/python -m myokit opencl` should list at least one device. If OpenCL finds
  no device, the tissue simulations cannot run — tell me and we'll sort it out.

If you get the environment working on a system other than Ubuntu, please note down what you did.
I'd like to add it to `setup.sh`.

## What the code does

It simulates a strip of heart muscle as a row of ~165 connected cells. Each cell is a stiff system
of ODEs (~40 state variables). The simulation runs in two stages:

1. **Pre-pacing.** Each of the 3 cell types is simulated alone for 300 beats so it settles into a
   steady rhythm. Uses CVODES via `myokit.Simulation`.
2. **Tissue run.** Those settled states are loaded into the strip, which is then simulated as a
   coupled system on the GPU/CPU via `myokit.SimulationOpenCL`.

Entry point: `run_strand.py`. Core: `chanmap/strand.py::simulate_strand`.

## Current cost

- One simulated heartbeat of tissue: **~20 minutes**
- A 4-beat run: **39 minutes** (male) and **21 minutes** (female, which is a shorter strip)
- I need **hundreds** of these runs across different parameter settings.

I have not profiled the split between stage 1 and stage 2. **Measure that first** — it decides
where the work should go.

## Where I think the wins are

These are guesses. Trust your measurements over them.

1. **Cache the pre-paced states.** Stage 1 is re-run from scratch on every single simulation, but
   its result depends only on `(sex, layer, conductance factors, cycle length, beat count)`. The
   same states get recomputed over and over. Cache them on disk, keyed by those inputs.
2. **Run independent simulations in parallel.** Each run is completely independent of the others.
   Right now they go one at a time.
3. **Log less.** `simulate_strand` logs membrane voltage for every cell at every millisecond. Some
   analyses need all of it; some need far less.

## The trap — please read this

`SimulationOpenCL` uses forward Euler with a step size I have set to `dt = 0.001 ms`. Its own
default is `0.005`.

**Do not raise it.** At `dt >= 0.0025` the simulation does not crash, does not warn, and does not
produce NaN. It produces cells whose internal calcium runs away to impossible levels and that
never reset between beats. The output looks like a real heart rhythm abnormality. It is entirely
numerical. I lost time to this before I found it.

The same applies to any other change that trades accuracy for speed. Faster is only useful if the
numbers stay right.

## The tests

```bash
pytest tests/            # ~1 minute, run this constantly
pytest tests/ --runslow  # ~25 minutes, run before you tell me you're done
```

The fast tests pin the simulation's known-correct outputs. The slow test specifically catches the
calcium blow-up above. **If a test fails after a change that was only meant to be faster, the
change is wrong, not the test.**

## What done looks like

1. Measurably faster — tell me the before and after numbers, and how you measured them.
2. `pytest tests/ --runslow` passes.
3. The results are *identical*, not just similar. If a change makes outputs differ at all, tell me
   before assuming it's fine.
4. A short note: what you measured, what you changed, what you tried that didn't help.

## What not to change

- The physics or the model equations.
- `dt`, unless you can show the slow test still passes and the outputs are unchanged.
- The public interface of `simulate_strand` — I have scripts that call it.

## Scale

A few days of evening work. If it's ballooning, stop and tell me — that means I specified it badly.
