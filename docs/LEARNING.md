# How this project works

The goal is to be able to say, for every line of this project, *why it is the way it is*, from
having built it, not from having approved it.

## Roles

- **Ben** designs and writes the core logic: ingestion, cleaning, EDA, features, models,
  evaluation, pipeline design, and the infrastructure choices.
- **The mentor (Claude)** provides scaffolding, interfaces, tests, and a stage guide; answers
  questions with hints first; and reviews pull requests the way a senior engineer would, asking
  questions before suggesting rewrites. Full solutions only when Ben asks for one.

## The loop for each stage

1. **Read the stage guide** in `docs/stages/`. It covers the concepts, why the stage exists, the
   decisions that are yours, and what "done" means.
2. **Look at the scaffold.** Functions marked `TODO(you)` raise `NotImplementedError`. Signatures
   are a suggested contract; change them if you can defend it, and update the tests to match.
3. **Make the tests pass.** `pytest -ra` lists open TODOs as skips. Once you implement a function,
   its tests run for real.
4. **Record your decisions** in `docs/decisions/` (template there). One short entry per real
   choice: options, what you picked, why, and what would make you change your mind. This is your
   interview prep, written as you go.
5. **Open a PR** from a branch named `stage-NN-topic`. Ask for a review in the project thread.
6. **Answer the interview check** at the end of the guide, in your own words, without notes.
7. When the stage merges, the mentor writes the next stage's scaffold **on top of your code**.

## Why scaffolds are written one stage at a time

Each stage's interfaces depend on what you designed in the previous one. Writing all of them up
front would lock in designs you haven't made yet, which is the opposite of the point. The
[roadmap](ROADMAP.md) fixes the destination; the details are decided as you get there.

## Getting help

Ask in the project thread. Say what you tried and what you expected. You'll get the smallest hint
that unblocks you; ask for a bigger one, or for the solution, if you want it.
