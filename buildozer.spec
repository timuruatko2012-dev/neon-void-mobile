[app]
title = Neon Void
package.name = neonvoid
package.domain = com.neonvoid.arcade
source.dir = .
source.include_exts = py,png,jpg,json,wav,ogg
version = 1.0.0
requirements = hostpython3==3.11.6,python3==3.11.6,pygame
orientation = landscape
fullscreen = 1
android.permissions = VIBRATE
android.api = 33
android.minapi = 21
android.ndk = 25b
android.archs = arm64-v8a
android.allow_backup = True
[buildozer]
log_level = 2
warn_on_root = 0
