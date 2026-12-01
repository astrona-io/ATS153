# Packages And Repositories

You need a program that your server does not have. You could download it from a website, but then you must find the right version, check that it fits your system and remember to update it. Linux distributions solve this with packages and repositories. This page explains both, and shows how `apt` finds a package before it installs anything.

## Packages, dpkg and apt

A package is one file that holds a program, its files and a short description. On Ubuntu and Debian, a package file ends in `.deb`. The description, called the control data, names the package, its version, its architecture (the processor type it runs on, or `all` when it runs on any) and the other packages it needs.

Two programs work with these files. `dpkg` is the low-level tool: it unpacks a `.deb` file, records its files in a database and removes them again. `apt` is the package manager (the program that finds packages, works out what else they need and asks `dpkg` to install them). You use `apt` for daily work and `dpkg` to ask questions about the packages that are installed.

A repository is a collection of packages with an index, a file that lists every package, its version and its checksum. Ubuntu runs large repositories on the internet. A company or a lab can run its own, even in a local folder. Your playground has one in `/srv/lab-repo`. Start `bash` and list it:

```sh
bash
ls /srv/lab-repo
```

```text
Packages  starport-beacon_1.2.0_all.deb       starport-legacy_0.9.0_all.deb
Release   starport-chronometer_2.1.0_all.deb
```

The three `.deb` files are the packages. Their names follow the pattern `<name>_<version>_<architecture>.deb`. `Packages` is the index, and `Release` describes the repository. `dpkg-deb --info` prints the control data of one package file without installing it:

```sh
dpkg-deb --info /srv/lab-repo/starport-beacon_1.2.0_all.deb
```

```text
 new Debian package, version 2.0.
 size 578 bytes: control archive=218 bytes.
     159 bytes,     5 lines      control
 Package: starport-beacon
 Version: 1.2.0
 Architecture: all
 Maintainer: Starport Lab <lab@starport.invalid>
 Description: Beacon that reports the starport status
```

This command only reads the file. Real packages have more fields, such as `Depends` (the packages they need), but the five fields above are the minimum.

## Where apt looks for packages

`apt` does not search the internet. It reads a list of repositories from configuration files and keeps a local copy of each repository index. The main list is in `/etc/apt/sources.list.d/`:

```sh
ls /etc/apt/sources.list.d
```

```text
kubernetes.list  ubuntu.sources
```

`ubuntu.sources` names the Ubuntu repositories. It uses the newer deb822 format, with one field per line. `kubernetes.list` uses the older one-line format, which is easier to read:

```sh
cat /etc/apt/sources.list.d/kubernetes.list
```

```text
deb [signed-by=/etc/apt/keyrings/astrona-kubernetes-local.gpg] file:/opt/kubernetes-apt/v1.35/deb/ /
```

The line has four parts. `deb` means the repository holds binary packages. The options in square brackets say how to check the repository; `signed-by` names the key that signs its index. Then come the address of the repository and the folder of its index. Here the address starts with `file:`, so the repository is a local folder.

The local repository in `/srv/lab-repo` is not in the list yet, so `apt` cannot find its packages:

```sh
apt show starport-beacon
```

```text
N: Unable to locate package starport-beacon
E: No packages found
```

The diagram shows the path from the list of repositories to an installed program.

![Diagram: the sources list names the repositories, apt update downloads their indexes into the package lists, and apt install fetches the package and hands it to dpkg, which unpacks the files](images/apt-flow.svg)

## Add a repository and refresh the lists

To add a repository, you add one line to a file in `/etc/apt/sources.list.d/`. The folder belongs to `root`, so the change needs `sudo`. `tee` writes its input to a file, and with `sudo` it can write where `student` cannot:

```sh
echo 'deb [trusted=yes] file:/srv/lab-repo ./' | sudo tee /etc/apt/sources.list.d/lab-repo.list
```

```text
deb [trusted=yes] file:/srv/lab-repo ./
```

The index of this repository is in the same folder as the packages, so the folder part is `./`. The option `trusted=yes` tells `apt` to accept the repository without a signature. The lab repository has no signing key, so this is fine here. Never use `trusted=yes` for a repository on the internet: anyone who can change the files could then give you their own programs.

A new line in the list changes nothing yet. `apt update` downloads the index of every repository in the list and saves it in `/var/lib/apt/lists/`. It changes no installed program, but it needs `sudo` because it writes those files:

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

Each line is one file. `Get` means `apt` read a new or changed file, `Hit` means the file had not changed, and `Ign` means the file is missing and `apt` went on without it. The lab repository has no signature files, so its `InRelease` and `Release.gpg` lines say `Ign`. The Ubuntu addresses and the number of packages that can be upgraded differ on your machine: a computer with an Intel or AMD processor reads `archive.ubuntu.com` and `security.ubuntu.com`.

## Search and inspect a package

Now `apt` knows the three packages. `apt search` looks for a word in the names and descriptions of all packages in the lists:

```sh
apt search starport
```

```text
Sorting... Done
Full Text Search... Done
starport-beacon/unknown 1.2.0 all
  Beacon that reports the starport status

starport-chronometer/unknown,now 2.1.0 all [installed]
  Clock for the starport flight plans

starport-legacy/unknown,now 0.9.0 all [installed]
  Old beacon of the starport (replaced by starport-beacon)
```

Each result shows the name, the repository part (`unknown` here, because the lab repository has no name), the version and the architecture. `[installed]` marks the packages that are already on the system. `apt show` prints the details of one package:

```sh
apt show starport-beacon
```

```text
Package: starport-beacon
Version: 1.2.0
Maintainer: Starport Lab <lab@starport.invalid>
Installed-Size: unknown
Download-Size: 578 B
APT-Sources: file:/srv/lab-repo ./ Packages
Description: Beacon that reports the starport status
```

`APT-Sources` names the repository the package comes from. When two repositories offer the same package, `apt policy` shows every version and which one `apt` would install:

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

`Installed` is the version on the system, here none. `Candidate` is the version `apt install` would choose. The number `500` is the priority, the normal value for a repository; the highest priority and then the highest version wins. `apt search`, `apt show` and `apt policy` only read the lists, so they need no `sudo`.

To undo the change on this page, remove the line and refresh the lists, so that `apt` forgets the repository:

```sh
sudo rm /etc/apt/sources.list.d/lab-repo.list
sudo apt update
```

Add the line again before you go on, because the next page installs a package from this repository.

> [!NOTE]
> Fedora and RHEL use `.rpm` packages, `rpm` as the low-level tool and `dnf` as the package manager. Repositories are files in `/etc/yum.repos.d/`. `dnf search`, `dnf info` and `dnf repolist` match `apt search`, `apt show` and the list of repositories, and `dnf` refreshes its lists on its own.

> [!TIP]
> **Why this matters for Cloud Native:** A container image is built from the packages of a distribution. A `Dockerfile` line such as `RUN apt-get update && apt-get install -y curl` uses exactly this flow, so every container you build depends on the repositories in its sources list.

You now know that a package is a `.deb` file with control data, that a repository is a set of packages with an index, and that `apt` works only with the repositories in `/etc/apt/sources.list.d/` after `apt update` has read them. With the repository in place, the next step is to install from it.

## Common pitfalls

> [!WARNING]
> - A new line in `/etc/apt/sources.list.d/` does nothing until you run `sudo apt update`. Before that, `apt` still says `Unable to locate package`.
> - The file name must end in `.list` (one-line format) or `.sources` (deb822 format). `apt` ignores a file with any other ending.
> - `echo ... > /etc/apt/sources.list.d/lab-repo.list` with `sudo` in front of `echo` fails with `Permission denied`: the shell opens the file as `student`. Use `| sudo tee`.
> - `trusted=yes` turns off the signature check. Use it only for a local test repository.
