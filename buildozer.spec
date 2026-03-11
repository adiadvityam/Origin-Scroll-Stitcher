[app]


title = Scroll Stitcher


package.name = scrollstitcher

package.domain = org.adiv

source.dir = .

source.include_exts = py,png,jpg,kv,atlas


version = 0.1


requirements = python3,kivy,kivymd,opencv,numpy,pillow,jnius


presplash.filename = %(source.dir)s/logo_header.png


icon.filename = %(source.dir)s/icon.png

orientation = portrait

osx.python_version = 3
osx.kivy_version = 1.9.1

fullscreen = 0


android.api = 34


android.minapi = 24

android.archs = arm64-v8a, armeabi-v7a

android.allow_backup = True


[buildozer]


log_level = 2


warn_on_root = 0
