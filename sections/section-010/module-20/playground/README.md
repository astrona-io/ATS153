# Disks, Partitions And Mounts Playground

Author README for the ungraded playground. The guide is in `docs/overview.md`.

The playground runs one QEMU VM from the `24.04-cks` image of
[qcow2-base-image](https://github.com/astrona-io/qcow2-base-image) (Ubuntu
24.04), with an empty 1 GB data disk from `extraDisks` (serial
`cargo-disk`). The image reference is set once, in `config.yaml`.
`bootstrap/setup.sh` runs inside the VM as the `astrona` user. It hides the
image's Kubernetes login message and builds the starting state the guide
describes. The helper functions of `scripts/ci/lab-files/vm-helpers.sh` are
inlined, because astrona copies only this file into the VM.

The learner logs in as `student` with `astrona ssh astro-ats-153-playground-010-02`.
`validate.sh` only checks that the playground is ready; it grades nothing.

Not run end to end yet: the outputs on the pages were captured on Ubuntu 24.04
in a QEMU VM of the same image.
