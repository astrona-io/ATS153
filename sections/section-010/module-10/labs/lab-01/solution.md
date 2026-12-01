# Install Packages From A Local Repository — Solution

You solve this lab with `apt` and `dpkg`. Keep `astrona submit --watch` running in a second terminal: it grades the lab again and again while you work and records nothing. Each check passes as you finish its task.

## Step 1: look at the starting state

Start `bash` and move into the workspace:

```sh
bash
cd ~/packages-153-010-01-01
```

List the repository folder and the starport packages that are installed:

```sh
ls /srv/lab-repo
apt list --installed 'starport*'
```

```text
Packages  starport-beacon_1.2.0_all.deb       starport-legacy_0.9.0_all.deb
Release   starport-chronometer_2.1.0_all.deb
Listing... Done
starport-chronometer/now 2.1.0 all [installed,local]
starport-legacy/now 0.9.0 all [installed,local]
```

`[installed,local]` means the packages were installed from their files, not from a repository that `apt` knows. `apt` cannot find `starport-beacon` yet:

```sh
apt policy starport-beacon
```

```text
N: Unable to locate package starport-beacon
```

## Step 2: add the repository (check `lab-repo`)

Write the repository line to a new file in `/etc/apt/sources.list.d/`. The folder belongs to `root`, so pipe the line into `sudo tee`:

```sh
echo 'deb [trusted=yes] file:/srv/lab-repo ./' | sudo tee /etc/apt/sources.list.d/lab-repo.list
```

```text
deb [trusted=yes] file:/srv/lab-repo ./
```

Refresh the package lists, so that `apt` reads the index of the new repository:

```sh
sudo apt update
```

```text
Get:1 file:/opt/kubernetes-apt/v1.35/deb  InRelease [1523 B]
Get:2 file:/srv/lab-repo ./ InRelease
Ign:2 file:/srv/lab-repo ./ InRelease
Get:3 file:/srv/lab-repo ./ Release [444 B]
Get:4 file:/srv/lab-repo ./ Release.gpg
Ign:4 file:/srv/lab-repo ./ Release.gpg
Get:5 file:/srv/lab-repo ./ Packages [1553 B]
Hit:6 http://ports.ubuntu.com/ubuntu-ports noble InRelease
Hit:7 http://ports.ubuntu.com/ubuntu-ports noble-updates InRelease
Hit:8 http://ports.ubuntu.com/ubuntu-ports noble-backports InRelease
Hit:9 http://ports.ubuntu.com/ubuntu-ports noble-security InRelease
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
56 packages can be upgraded. Run 'apt list --upgradable' to see them.
```

The Ubuntu addresses and the number of packages that can be upgraded differ on your machine. Check that `apt` now offers version 1.2.0 from the lab repository:

```sh
apt policy starport-beacon
```

```text
starport-beacon:
  Installed: (none)
  Candidate: 1.2.0
  Version table:
     1.2.0 500
        500 file:/srv/lab-repo ./ Packages
```

## Step 3: install starport-beacon (check `beacon-installed`)

```sh
sudo apt install -y starport-beacon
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
```

The output is shortened: the `needrestart` lines at the end are left out. Run the new program and check the state of the package:

```sh
starport-beacon
dpkg -l starport-beacon
```

```text
starport beacon: all systems normal
Desired=Unknown/Install/Remove/Purge/Hold
| Status=Not/Inst/Conf-files/Unpacked/halF-conf/Half-inst/trig-aWait/Trig-pend
|/ Err?=(none)/Reinst-required (Status,Err: uppercase=bad)
||/ Name            Version      Architecture Description
+++-===============-============-============-=======================================
ii  starport-beacon 1.2.0        all          Beacon that reports the starport status
```

## Step 4: purge starport-legacy (check `legacy-purged`)

`apt remove` would keep the configuration file. `apt purge` removes it too:

```sh
sudo apt purge -y starport-legacy
```

```text
Reading package lists... Done
Building dependency tree... Done
Reading state information... Done
The following packages will be REMOVED:
  starport-legacy*
0 upgraded, 0 newly installed, 1 to remove and 56 not upgraded.
After this operation, 0 B of additional disk space will be used.
(Reading database ... 115024 files and directories currently installed.)
Removing starport-legacy (0.9.0) ...
(Reading database ... 115023 files and directories currently installed.)
Purging configuration files for starport-legacy (0.9.0) ...
```

`dpkg` first removes the program files, then the configuration files. The number of files in the database differs on your machine. Check that nothing is left:

```sh
dpkg -l starport-legacy
ls /etc/starport-legacy.conf
```

```text
dpkg-query: no packages found matching starport-legacy
ls: cannot access '/etc/starport-legacy.conf': No such file or directory
```

## Step 5: find the owner of flight-clock (check `package-owner`)

`dpkg -S` names the package that owns a file:

```sh
dpkg -S /usr/bin/flight-clock
```

```text
starport-chronometer: /usr/bin/flight-clock
```

Keep the part before the colon and save it to `owner.txt`:

```sh
dpkg -S /usr/bin/flight-clock | cut -d: -f1 > owner.txt
cat owner.txt
```

```text
starport-chronometer
```

## Step 6: submit

When `astrona submit --watch` shows every check passing, stop it with Ctrl+C and run `astrona submit`. This grades the lab for real, ends the attempt and removes the lab. To undo the work on your own machine, run `sudo apt remove starport-beacon`, remove `/etc/apt/sources.list.d/lab-repo.list` with `sudo rm` and run `sudo apt update`.

## Common pitfalls

> [!WARNING]
> - The repository file does nothing until `sudo apt update` reads it, and it must end in `.list`.
> - `apt remove starport-legacy` leaves `/etc/starport-legacy.conf` and the state `rc`. Purge the package.
> - Do not remove `starport-chronometer`: the last task asks which package owns `/usr/bin/flight-clock`, and the file is gone once its package is removed.
