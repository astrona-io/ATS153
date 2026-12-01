# Remote Access With SSH Playground

Author README for the ungraded playground. The guide is in `docs/overview.md`.

The playground runs two QEMU VMs from the `24.04-cks` image of
[qcow2-base-image](https://github.com/astrona-io/qcow2-base-image) (Ubuntu
24.04) on the network `10.30.1.0/24`: `workstation` (`10.30.1.10`) and
`server` (`10.30.1.20`). The image reference is set once per VM, in
`config.yaml`. There is no root `bootstrap` and no `sshAccess`, because the
learner sets up the SSH keys. `bootstrap/workstation.sh` runs inside
`workstation` as the `astrona` user. It hides the image's Kubernetes login
message and removes any key pair, client configuration and saved host keys of
`student`. The helper functions of `scripts/ci/lab-files/vm-helpers.sh` are
inlined, because astrona copies only this file into the VM.
`bootstrap/server.sh` builds `server`: the user `ops` with the password
`starport-ops`, and an SSH server that accepts passwords.

The learner logs in as `student` with `astrona ssh astro-ats-153-playground-010-03-workstation`.
`validate.sh` runs on `workstation` and only checks that the playground is ready
(the server answers on port 22); it grades nothing.

Not run end to end yet: the outputs on the pages were captured on Ubuntu 24.04
in a QEMU VM of the same image.
