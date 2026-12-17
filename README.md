# YTCD – YouTube-videók és hang letöltése

64 bites Windows 10/11 (x64) gépen csomagold ki a teljes mappát, majd kattints duplán az YTCD.exe fájlra. Első indításkor internetkapcsolat kell. Ha nincs megfelelő Python, az indító a Windows winget csomagkezelőjével megpróbálja telepíteni a Python 3.13-at. Ha a winget hiányzik, telepítsd a 64 bites Pythont (3.11 vagy újabb, Tcl/Tk és pip támogatással) a https://www.python.org/downloads/windows/ oldalról.

A program a %LOCALAPPDATA%\YTCD mappába telepíti a yt-dlp, az FFmpeg, az FFprobe és a Node.js összetevőket. Ezt a mappát nem kell átvinned. A telepítés közben hagyd nyitva az ablakot. A későbbi indítások a már telepített eszközöket használják.

1. Illeszd be egy YouTube-videó linkjét.
2. Válassz MP4 videót vagy MP3 hangot és mentési mappát.
3. Kattints a Letöltés gombra. A kép és a hang külön is érkezhet, ezért a százalék újraindulhat. A kész fájl helye feldolgozás után jelenik meg.

Ha változik a YouTube és a letöltés hibát jelez, próbáld meg a Függőségek frissítése gombot vagy a Ctrl+R billentyűkombinációt. A bejelentkezést igénylő videókhoz a program nem használ böngészős sütiket.


