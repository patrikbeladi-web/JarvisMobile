[app]
title = JARVIS Mobile
package.name = jarvismobile
package.domain = org.stark.jarvis
source.dir = .
source.include_exts = py,png,jpg,kv,atlas
version = 1.2
requirements = python3,kivy==2.3.0,requests,urllib3,charset-normalizer,idna,certifi,openssl,plyer,pyjnius
android.permissions = INTERNET, RECORD_AUDIO, VIBRATE, WAKE_LOCK
android.api = 34
android.minapi = 28
android.accept_catch_all = True
orientation = portrait
