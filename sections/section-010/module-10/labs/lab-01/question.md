# Install Packages From A Local Repository

The team keeps its own packages in a local repository in `/srv/lab-repo`, but `apt` on this server does not know it yet. The old package `starport-legacy` is still installed and must go, settings and all.

1. Add `/srv/lab-repo` as a repository with the line `deb [trusted=yes] file:/srv/lab-repo ./` in a file in `/etc/apt/sources.list.d/`, so that `apt` offers `starport-beacon` 1.2.0.
2. Install `starport-beacon` from that repository.
3. Remove `starport-legacy` together with its configuration file `/etc/starport-legacy.conf`.
4. Find the package that owns the program `/usr/bin/flight-clock`, and save its name alone to `owner.txt` in `~/packages-153-010-01-01`.

You are done when `astrona submit --watch` shows every check passing. Do not remove `starport-chronometer`, and do not change the files in `/srv/lab-repo`.
