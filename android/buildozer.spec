[app]
title = tviv Safe
package.name = tvivsafe
package.domain = org.tviv
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
version = 0.1.0
requirements = python3,kivy,kivymd,cryptography,argon2-cffi,pillow
orientation = portrait
fullscreen = 0
android.permissions = INTERNET
android.api = 31
android.minapi = 24
android.archs = arm64-v8a, armeabi-v7a
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 1
