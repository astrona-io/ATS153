# Install Software With apt

A fresh Linux server has only the programs of its base image. To run a web server, a database client or a debugging tool, you install it as a package. A package is one file that holds a program, its configuration files and a description of what it needs.

This module explains how Ubuntu finds packages in repositories and how you install, inspect and remove them with `apt` and `dpkg`. You work with a small local repository on your playground, so every command works without the internet.

## What you will learn

After this module, you can:

- explain what a package, a repository and a package manager are;
- add a repository to `/etc/apt/sources.list.d` and refresh the package lists with `apt update`;
- find a package with `apt search`, `apt show` and `apt policy`;
- install a package with `apt install` and list its files with `dpkg -L`;
- find the package that owns a file with `dpkg -S`;
- tell `apt remove` and `apt purge` apart.

## How the module is laid out

**Packages And Repositories** explains what a package is, where `apt` looks for packages, and how you add a repository and search it. **Installing And Removing Packages** installs a package, looks inside it and removes it again. A lab follows it, and a short summary and a knowledge check close the module.

## Before you start

You should be able to open a terminal, start `bash`, move between folders with `cd` and read a file with `cat`. Installing and removing packages changes the whole system, so these commands use `sudo` (a command that runs one command as the administrator user `root`).

## Your playground

Your playground is an Ubuntu 24.04 virtual machine. You are logged in as the user `student`. The folder `/srv/lab-repo` holds a small package repository with three example packages: `starport-beacon`, `starport-chronometer` and `starport-legacy`. Two of them are already installed. The repository is not yet known to `apt`; you add it on the first page.

Start your playground now and keep it running while you read:

<!-- astrona:playground -->
