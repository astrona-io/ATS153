---
title: Common Mistakes
order: 1
summary: The mistakes that keep a check red in this lab, and how to fix each one.
---

# Common Mistakes

Each mistake below keeps one check red. The fix is one or two commands.

## apt still says "Unable to locate package"

A new file in `/etc/apt/sources.list.d/` does nothing until `apt` reads it. Run `sudo apt update`, then `apt policy starport-beacon` again.

## apt ignores the repository file

`apt` reads only files that end in `.list` or `.sources`. A file named `lab-repo` or `lab-repo.txt` is skipped. Rename it with `sudo mv` and run `sudo apt update`.

## Permission denied when writing the repository file

`sudo echo ... > /etc/apt/sources.list.d/lab-repo.list` fails, because the shell opens the file as `student` before `sudo` runs. Pipe the line into `sudo tee` instead.

## The configuration file is still there

`apt remove starport-legacy` keeps `/etc/starport-legacy.conf`, and `dpkg -l` shows the state `rc`. Run `sudo apt purge starport-legacy`; it works on a removed package too.

## owner.txt holds the whole line

`dpkg -S` prints `starport-chronometer: /usr/bin/flight-clock`. The check reads the part before the colon, so the whole line also passes, but a file that names a path or a different package does not. Write the file again with `>`.
