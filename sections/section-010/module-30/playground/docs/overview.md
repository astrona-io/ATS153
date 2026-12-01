# Guided Practice: Log In With SSH

This is a playground, not a lab. Nothing is graded. Use it to follow the commands on the module pages.

## Starting state

The playground has two Ubuntu 24.04 virtual machines on the private network `10.30.1.0/24`. The terminal opens on `workstation` (`10.30.1.10`), where you are logged in as the user `student`. `student` has no key pair, no `~/.ssh/config` and no saved host keys yet.

The second machine is `server` (`10.30.1.20`). It has the user `ops` with the password `starport-ops`, and its SSH server accepts passwords.

The terminal starts in the small shell `sh`. Start `bash` first:

```sh
bash
```

## Things to try

1. Log in with `ssh ops@10.30.1.20`, answer the host key question, type the password, and leave with `exit`.
2. Find the saved host key with `ssh-keygen -F 10.30.1.20`.
3. Create a key pair with `ssh-keygen -t ed25519` and install it with `ssh-copy-id ops@10.30.1.20`.
4. Run `ssh ops@10.30.1.20 hostname`, which asks for no password now.
5. Add a `Host depot` block to `~/.ssh/config` with `nano`, then try `ssh depot hostname` and `ssh -G depot`.
6. Copy a file to the server with `scp <file> depot:` and back with `scp depot:<file> <copy>`.

## Clean up

Delete the copies with `ssh depot rm <file>` and `rm`. Log in to the server, delete your line from `~/.ssh/authorized_keys` with `nano`, and leave. On `workstation`, run `rm ~/.ssh/config ~/.ssh/id_ed25519 ~/.ssh/id_ed25519.pub` and `ssh-keygen -R 10.30.1.20`. Leave `bash` with `exit`. The playground is removed when you finish the module.
