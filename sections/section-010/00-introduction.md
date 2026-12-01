# Packages, Disks And Remote Access

A Linux server is rarely finished on the day it starts. You install new software on it, give it more storage, and work on it from another machine over the network. These three jobs come up on every server you look after, and on every node of a Kubernetes cluster.

The section starts with software. You learn what a package is, where `apt` finds packages, and how to install, inspect, remove and purge them. `dpkg` shows which files a package installed and which package owns a file.

Next, you add storage. You find a new disk by a stable name, divide it into partitions with `parted`, create a file system with `mkfs.ext4` and mount it. A line in `/etc/fstab` then mounts it again at every boot.

Last, you reach another machine with SSH (Secure Shell). You log in with a password, check the host key of the server, replace the password with a key pair, and give the server a short name in `~/.ssh/config` so that `ssh` and `scp` find it.

## What you will learn

When you finish this section, you will be able to:

- Explain what a package and a repository are, and refresh the package lists with `apt update`.
- Install, remove and purge packages with `apt`, and ask `dpkg` about installed packages and their files.
- List disks with `lsblk`, and create a GPT partition table and a partition with `parted`.
- Create an ext4 file system, mount it, and mount it at boot with a checked line in `/etc/fstab`.
- Log in to another host with `ssh`, check its host key, and set up a key-based login with `ssh-keygen` and `ssh-copy-id`.
- Give a host a short name in `~/.ssh/config` and copy files to it and from it with `scp`.
