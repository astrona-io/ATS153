# Starting Environment

The lab has two Ubuntu 24.04 VMs (virtual machines) on the private network `10.30.1.0/24`. `workstation` (`10.30.1.10`) is your VM, where you work as `student`. `server` (`10.30.1.20`) runs the SSH server and has the user `ops` with the password `starport-ops`; it accepts password logins.

`student` has no key pair, no `~/.ssh/config` and no saved host keys. `ops` has no `~/.ssh` folder. The workspace `~/ssh-153-010-03-01` holds `flight-manifest.txt`.

Set up key-based login from `workstation` to `server`, give the server a short name and copy the file to it.
