#!/usr/bin/env python3
"""Tùy chỉnh dự án Android do Capacitor sinh ra (chạy tự động trong GitHub Actions).
Việc làm: khóa màn hình dọc, ẩn thanh hệ thống, nút Back thông minh, icon thích ứng, số phiên bản."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ANDROID = os.path.join(ROOT, "android")
MAIN = os.path.join(ANDROID, "app", "src", "main")
APP_ID = json.load(open(os.path.join(ROOT, "capacitor.config.json"), encoding="utf-8"))["appId"]

def read(p):
    return open(p, encoding="utf-8").read()

def write(p, s):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(s)

def must_replace(text, old, new, label):
    if old not in text:
        sys.exit("Không tìm thấy mẫu cần sửa (" + label + "). Mẫu Capacitor có thể đã đổi.")
    return text.replace(old, new, 1)

# 1) AndroidManifest: khóa màn hình dọc + quyền rung
mf = os.path.join(MAIN, "AndroidManifest.xml")
s = read(mf)
if "screenOrientation" not in s:
    s = must_replace(s, 'android:launchMode="singleTask"',
                     'android:launchMode="singleTask"\n            android:screenOrientation="portrait"', "activity")
if "VIBRATE" not in s:
    s = must_replace(s, '<uses-permission android:name="android.permission.INTERNET" />',
                     '<uses-permission android:name="android.permission.INTERNET" />\n    <uses-permission android:name="android.permission.VIBRATE" />', "permission")
write(mf, s)

# 2) MainActivity: toàn màn hình, giữ màn hình sáng, nút Back = tạm dừng / về menu / thoát
java_dir = os.path.join(MAIN, "java", *APP_ID.split("."))
java = '''package %(pkg)s;

import android.os.Bundle;
import android.view.WindowManager;
import android.webkit.WebView;
import androidx.activity.OnBackPressedCallback;
import androidx.core.view.WindowCompat;
import androidx.core.view.WindowInsetsCompat;
import androidx.core.view.WindowInsetsControllerCompat;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {

    private static final String BACK_JS =
        "(function(){try{"
      + "if(typeof running==='undefined')return 'exit';"
      + "if(running&&!paused){togglePause();return 'ok';}"
      + "if(running&&paused){exitToMenu();return 'ok';}"
      + "if(state==='GAMEOVER'){exitToMenu();return 'ok';}"
      + "return 'exit';}catch(e){return 'exit';}})()";

    @Override
    public void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        hideSystemBars();
        getOnBackPressedDispatcher().addCallback(this, new OnBackPressedCallback(true) {
            @Override
            public void handleOnBackPressed() {
                handleBack();
            }
        });
    }

    @Override
    public void onWindowFocusChanged(boolean hasFocus) {
        super.onWindowFocusChanged(hasFocus);
        if (hasFocus) hideSystemBars();
    }

    private void hideSystemBars() {
        WindowInsetsControllerCompat c = WindowCompat.getInsetsController(getWindow(), getWindow().getDecorView());
        c.setSystemBarsBehavior(WindowInsetsControllerCompat.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        c.hide(WindowInsetsCompat.Type.systemBars());
    }

    private void handleBack() {
        WebView wv = (getBridge() != null) ? getBridge().getWebView() : null;
        if (wv == null) {
            finish();
            return;
        }
        wv.evaluateJavascript(BACK_JS, value -> {
            if (value == null || value.contains("exit")) finish();
        });
    }
}
''' % {"pkg": APP_ID}
write(os.path.join(java_dir, "MainActivity.java"), java)

# 3) Icon thích ứng: nền màu hồng đặc + lớp trước đã sinh bởi capacitor-assets
adaptive = '''<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/ic_launcher_background"/>
    <foreground>
        <inset android:drawable="@mipmap/ic_launcher_foreground" android:inset="16.7%"/>
    </foreground>
</adaptive-icon>
'''
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    write(os.path.join(MAIN, "res", "mipmap-anydpi-v26", name), adaptive)
write(os.path.join(MAIN, "res", "values", "ic_launcher_background.xml"),
      '<?xml version="1.0" encoding="utf-8"?>\n<resources>\n    <color name="ic_launcher_background">#FFC2DD</color>\n</resources>\n')

# 4) Số phiên bản (mỗi lần build tăng lên để cài đè được)
gp = os.path.join(ANDROID, "app", "build.gradle")
g = read(gp)
code = os.environ.get("VERSION_CODE", "1")
name = os.environ.get("VERSION_NAME", "1.0")
g, n1 = re.subn(r"versionCode\s+\d+", "versionCode " + code, g, count=1)
g, n2 = re.subn(r'versionName\s+"[^"]*"', 'versionName "' + name + '"', g, count=1)
if n1 != 1 or n2 != 1:
    sys.exit("Không sửa được versionCode/versionName trong build.gradle")
write(gp, g)

print("Đã tùy chỉnh Android xong: appId=%s versionCode=%s versionName=%s" % (APP_ID, code, name))
