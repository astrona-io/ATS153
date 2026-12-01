# Guided Practice: Install And Remove Packages

This is a playground, not a lab. Nothing is graded. Use it to follow the commands on the module pages.

## Starting state

The virtual machine runs Ubuntu 24.04 with `apt` and `dpkg`. You are logged in as the user `student`, who can use `sudo`. The folder `/srv/lab-repo` is a local package repository with the packages `starport-beacon`, `starport-chronometer` and `starport-legacy`. `starport-chronometer` and `starport-legacy` are installed. No file in `/etc/apt/sources.list.d/` names the repository yet.

The terminal starts in the small shell `sh`. Start `bash` first:

```sh
bash
```

## Things to try

1. Look at `ls /srv/lab-repo` and `dpkg-deb --info /srv/lab-repo/starport-beacon_1.2.0_all.deb`.
2. Add the repository with `echo 'deb [trusted=yes] file:/srv/lab-repo ./' | sudo tee /etc/apt/sources.list.d/lab-repo.list`, then run `sudo apt update`.
3. Search and inspect with `apt search starport`, `apt show starport-beacon` and `apt policy starport-beacon`.
4. Install with `sudo apt install starport-beacon`, run `starport-beacon`, then try `dpkg -l starport-beacon`, `dpkg -L starport-beacon` and `dpkg -S /usr/bin/flight-clock`.
5. Run `sudo apt remove starport-legacy`, look at `dpkg -l starport-legacy` and `/etc/starport-legacy.conf`, then run `sudo apt purge starport-legacy`.

## Clean up

Remove the package you installed with `sudo apt remove starport-beacon`. Install `starport-legacy` again with `sudo apt install starport-legacy` if you purged it. To make `apt` forget the repository, run `sudo rm /etc/apt/sources.list.d/lab-repo.list` and `sudo apt update`. Leave `bash` with `exit`. The playground is removed when you finish the module.
