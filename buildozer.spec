[app]
title = Neon Void
package.name = neonvoid
package.domain = com.neonvoid.arcade
source.dir = .
source.include_exts = py,png,jpg,json,wav,ogg
version = 1.0.0
icon.filename = %(source.dir)s/icon.png
presplash.filename = %(source.dir)s/presplash.png
requirements = hostpython3==3.10.14,python3==3.10.14,pygame
orientation = landscape
fullscreen = 1
android.permissions = VIBRATE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
p4a.branch = release-2024.01.21
[buildozer]
log_level = 2
warn_on_root = 0
