[app]
title = TVIV Safe
package.name = tvivsafe
package.domain = org.tviv
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json
source.exclude_dirs = .buildozer,bin,__pycache__,.venv,venv
version = 0.1.1
requirements = python3,kivy==2.3.1,kivymd==2.0.0,materialyoucolor==3.0.3,materialshapes,pycairo,pillow,exceptiongroup,asyncgui,asynckivy,cryptography,argon2-cffi
orientation = portrait
fullscreen = 0
android.api = 35
android.minapi = 24
android.archs = arm64-v8a
p4a.branch = master

[buildozer]
log_level = 2
warn_on_root = 1
