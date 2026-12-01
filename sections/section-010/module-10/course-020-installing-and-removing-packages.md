# Installing And Removing Packages

Finding a package is only the first step. You also need to install it, check what it put on the system and remove it cleanly when you no longer need it. When something breaks, you also want to know which package a file came from. This page does all of that with `apt` and `dpkg`.

The commands use the local repository `/srv/lab-repo` on your playground. Start `bash`, and check that the repository line is in place and the lists are fresh:

```sh
bash
cat /etc/apt/sources.list.d/lab-repo.list
sudo apt update
```

## Install a package

`apt install` looks up the package in the lists, works out which other packages it needs, fetches the `.deb` file and hands it to `dpkg`. It changes the system, so it needs `sudo`:

```sh
sudo apt install starport-beacon
```

```text
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
The following NEW packages will be installed:
  starport-beacon
0 upgraded, 1 newly installed, 0 to remove and 56 not upgraded.
Need to get 0 B/578 B of archives.
After this operation, 0 B of additional disk space will be used.
Get:1 file:/srv/lab-repo ./ starport-beacon 1.2.0 [578 B]
Selecting previously unselected package starport-beacon.
(Reading database ... 115026 files and directories currently installed.)
Preparing to unpack .../starport-beacon_1.2.0_all.deb ...
Unpacking starport-beacon (1.2.0) ...
Setting up starport-beacon (1.2.0) ...
Scanning processes...
Scanning linux images...

Running kernel seems to be up-to-date.

No services need to be restarted.

No containers need to be restarted.

No user sessions are running outdated binaries.

No VM guests are running outdated hypervisor (qemu) binaries on this host.
```

The output is shortened: the progress bars of the two `Scanning` lines are left out. `apt` first lists what it will do. A package with dependencies asks `Do you want to continue? [Y/n]`; type `y` and press Enter, or add `-y` to answer yes at once. The lines from `Selecting` to `Setting up` come from `dpkg`, which unpacks the files and runs the setup steps of the package. The last lines come from `needrestart`, a tool that checks whether running programs use old files. The number of files in the database and the number of packages that can be upgraded differ on your machine.

The package put the program `starport-beacon` in `/usr/bin`, so you can run it at once:

```sh
starport-beacon
```

```text
starport beacon: all systems normal
```

## Ask dpkg about installed packages

`dpkg` keeps a database of every installed package and every file it owns. Three questions come up all the time: is the package installed, which files does it have, and which package owns a file. All three only read the database, so they need no `sudo`.

`dpkg -l` lists installed packages with their state:

```sh
dpkg -l starport-beacon
```

```text
Desired=Unknown/Install/Remove/Purge/Hold
| Status=Not/Inst/Conf-files/Unpacked/halF-conf/Half-inst/trig-aWait/Trig-pend
|/ Err?=(none)/Reinst-required (Status,Err: uppercase=bad)
||/ Name            Version      Architecture Description
+++-===============-============-============-=======================================
ii  starport-beacon 1.2.0        all          Beacon that reports the starport status
```

The first two letters are the state. The first letter is what you asked for (`i` for install), the second is what is on the disk (`i` for installed). So `ii` means "installed and wanted". The three header lines explain every letter.

`dpkg -L` lists the files of a package:

```sh
dpkg -L starport-beacon
```

```text
/.
/usr
/usr/bin
/usr/bin/starport-beacon
```

`dpkg -S` works the other way: you give it a file, and it names the package that owns it. This is useful when you find a program and want to know where it came from:

```sh
dpkg -S /usr/bin/flight-clock
```

```text
starport-chronometer: /usr/bin/flight-clock
```

The part before the colon is the package name. A file that no package owns, for example one you created yourself, gives `dpkg-query: no path found matching pattern`.

## Remove or purge a package

A package can bring configuration files (files that hold its settings, usually in `/etc`). `dpkg` treats them with care: you may have changed them, so a normal remove keeps them. `starport-legacy` has one:

```sh
dpkg -L starport-legacy
```

```text
/.
/etc
/etc/starport-legacy.conf
/usr
/usr/bin
/usr/bin/starport-legacy
```

`apt remove` removes the program files and keeps the configuration files:

```sh
sudo apt remove starport-legacy
```

```text
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
The following packages will be REMOVED:
  starport-legacy
0 upgraded, 0 newly installed, 1 to remove and 56 not upgraded.
After this operation, 0 B of additional disk space will be used.
(Reading database ... 115027 files and directories currently installed.)
Removing starport-legacy (0.9.0) ...
```

`apt` asks `Do you want to continue? [Y/n]` before a remove; type `y`. Now `dpkg -l` shows the state `rc`: removed, but the configuration files remain. The file is still there:

```sh
dpkg -l starport-legacy
cat /etc/starport-legacy.conf
```

```text
Desired=Unknown/Install/Remove/Purge/Hold
| Status=Not/Inst/Conf-files/Unpacked/halF-conf/Half-inst/trig-aWait/Trig-pend
|/ Err?=(none)/Reinst-required (Status,Err: uppercase=bad)
||/ Name            Version      Architecture Description
+++-===============-============-============-========================================================
rc  starport-legacy 0.9.0        all          Old beacon of the starport (replaced by starport-beacon)
interval=30
```

`apt purge` removes the configuration files too. It works on a removed package and on an installed one. The `*` after the name in its plan marks a purge:

```sh
sudo apt purge starport-legacy
```

```text
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
The following packages will be REMOVED:
  starport-legacy*
0 upgraded, 0 newly installed, 1 to remove and 56 not upgraded.
After this operation, 0 B of additional disk space will be used.
(Reading database ... 115026 files and directories currently installed.)
Purging configuration files for starport-legacy (0.9.0) ...
```

Now `dpkg` has no record of the package, and the file is gone:

```sh
dpkg -l starport-legacy
ls /etc/starport-legacy.conf
```

```text
dpkg-query: no packages found matching starport-legacy
ls: cannot access '/etc/starport-legacy.conf': No such file or directory
```

![Diagram: apt install gives the state ii, apt remove gives the state rc with the configuration file kept, and apt purge removes the package and its configuration file](images/remove-and-purge.svg)

## Upgrades

`apt update` also tells you how many installed packages have a newer version in the lists. `apt list --upgradable` names them:

```sh
apt list --upgradable
```

```text
Listing... Done
binutils-aarch64-linux-gnu/noble-updates,noble-security 2.42-4ubuntu2.11 arm64 [upgradable from: 2.42-4ubuntu2.10]
binutils-common/noble-updates,noble-security 2.42-4ubuntu2.11 arm64 [upgradable from: 2.42-4ubuntu2.10]
binutils/noble-updates,noble-security 2.42-4ubuntu2.11 arm64 [upgradable from: 2.42-4ubuntu2.10]
```

The output is shortened to the first three packages; the list on your machine is different. `sudo apt upgrade` installs all of these new versions. On a server, run it on purpose, at a time when a restarted service does no harm. You do not need it for this module.

Older guides use `apt-get` and `apt-cache` (for example `apt-get install` and `apt-cache policy`). They do the same work and are better in scripts, because their output does not change between versions. `apt` is the command for people at a terminal.

## Clean up

To put the playground back, remove the package you installed. `starport-legacy` is gone for good after the purge; to get it back, install it again from the repository with `sudo apt install starport-legacy`.

```sh
sudo apt remove starport-beacon
```

> [!NOTE]
> On Fedora and RHEL, `sudo dnf install <name>` and `sudo dnf remove <name>` install and remove packages. `rpm -qa` lists installed packages, `rpm -ql <name>` lists the files of a package and `rpm -qf <file>` names the package that owns a file. `dnf remove` keeps changed configuration files as `.rpmsave` copies, so there is no separate purge.

> [!TIP]
> **Why this matters for Cloud Native:** Every package in a container image is code that can have security bugs. Install only what the container needs, and remove build tools before the image is finished. `dpkg -l` inside a running container (`kubectl exec <pod> -- dpkg -l`) shows exactly which packages it carries.

You can now install a package with `apt install`, check it with `dpkg -l`, `dpkg -L` and `dpkg -S`, and choose between `apt remove`, which keeps the configuration files, and `apt purge`, which removes them too.

## Common pitfalls

> [!WARNING]
> - `apt install` without `sudo` fails with `Could not open lock file /var/lib/dpkg/lock-frontend - open (13: Permission denied)`. Add `sudo`.
> - Right after a server starts, the automatic update job can hold the lock. `apt` then prints `Waiting for cache lock: Could not get lock /var/lib/dpkg/lock-frontend. It is held by process 3567 (unattended-upgr)` and waits; the process ID differs. Let it wait; never delete the lock files.
> - `dpkg -S` needs the full path of the file. Use `command -v <program>` first if you only know the program name.
> - `apt remove` leaves the configuration files and the state `rc`. Use `apt purge` when the old settings must go too.
