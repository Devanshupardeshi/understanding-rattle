# Build Rattle on Linux

Use a trusted x86-64 Linux machine with AVX2. Rattle is a research preview. Do this work in an isolated development environment, on code you trust. [Read the upstream warning](https://github.com/anthropics/rattle/tree/3237c1496bb7566637d2bacf51c67d8c984d4e56#security-considerations) before using the compiler.

## Pick a route

| Situation | First action |
| --- | --- |
| You just want to see a real build | Open the [Linux workflow runs](https://github.com/Devanshupardeshi/understanding-rattle/actions/workflows/rattle.yml). Read the job log for the commit you care about. |
| You have a compiler already | Check the revision and path below. Keep your existing build. |
| You want a local build from source | Reserve 32 GiB RAM for bootstrap and begin with the host checks. |
| You are on Windows or macOS | Use a suitable Linux environment for the compiler. You can read the examples anywhere. Avoid checking the upstream source out on a Windows filesystem. It contains names Windows reserves. |

## Check the host

The [build notes](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/README.md#getting-started) call for 16 GiB RAM for ordinary use, about 10 GB of space, GCC, network access and [Bazelisk](https://bazel.build/install/bazelisk) available as `bazel`. Allow additional disk space for bootstrap and caches. A source build also needs [rustup](https://rustup.rs), Bash 4.4+ and GNU coreutils 8.31+. On 12 cores upstream estimates four to six hours for the first bootstrap.

```bash
uname -sm
grep -m1 -w avx2 /proc/cpuinfo
free -h
df -h .
command -v bazel gcc git rustup python3
bash --version | head -1
ls --version | head -1
```

Expect `Linux x86_64`. If the AVX2 check is empty, move the build to a compatible host. The model makes [further machine assumptions](https://github.com/anthropics/rattle/blob/3237c1496bb7566637d2bacf51c67d8c984d4e56/rattle/docs/THREAT_MODEL.md#the-machine).

## Use two sibling directories

Start in a parent directory. Skip any clone you already have. If a checkout contains work, leave it alone and use a fresh parent. Our [Bazel module](../MODULE.bazel) points at the inner `rattle/` folder.

```bash
git clone https://github.com/Devanshupardeshi/understanding-rattle.git
git clone https://github.com/anthropics/rattle.git
git -C rattle checkout --detach 3237c1496bb7566637d2bacf51c67d8c984d4e56
git -C rattle rev-parse HEAD
```

For a fresh clone, build the compiler once. The top-level checkout also contains AnTT and the x86 model. Keep them together.

```bash
(cd rattle/antt && rustup target add x86_64-unknown-linux-musl)
(cd rattle/rattle && ./bootstrap.sh)
test -x rattle/rattle/build/rattle
```

A long quiet period can be normal. Check available disk and memory before restarting. Verify that the compiler and sources came from the same revision.

## Check the first target

From the parent directory, enter this guide's root. The first proved build also checks library code, so allow time for it.

```bash
cd understanding-rattle
bazel build //examples/slots:slots
bazel test //examples/slots:slots_test
```

If the build succeeds and the test target passes, read [the allocation contract](contracts.md). A successful test demonstrates specific inputs. A successful proved build establishes the reviewed clauses within the toolchain's assumptions.

If your compiler lives elsewhere, pass the directory containing Rattle's `MODULE.bazel`, `bazel/` and `build/rattle`. Use the override on each Bazel invocation.

```bash
export RATTLE_WORKSPACE=/absolute/path/to/rattle/rattle
bazel build --override_module=rattle="$RATTLE_WORKSPACE" //examples/slots:slots
```

## What CI trusts

The [fast workflow](../.github/workflows/rattle.yml) uses a [pinned community installer](https://github.com/CS21B043/setup-rattle/blob/904e1c6fca6a3562a1964d2b281451dd12ba0316/action.yml) on a hosted Linux runner. It checks an archive and compiler digest, fetches the corresponding Anthropic sources, and caches Bazel results. The compiler hash reported by [independent builders](https://github.com/anthropics/rattle/issues/13) is below.

```text
f33002fbf311d44a0c1d4df229dbcbed5bdb06e401a992fb12f615fdc35747e0
```

This lets you compare bytes. It provides no audit of the compiler, installer or cache. The [fresh review](review.md) uses the same compiler hash with a new proof output directory. You can also bootstrap from source and compare the resulting compiler. The workflow is limited to trusted pushes on main and manual runs. Review changes before running this preview on them.
