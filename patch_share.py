# Adds "receive shared text/links from other apps" to the Android build.
import re
def must(s, a):
    assert a in s, "Anchor not found: " + a
    return s

# 1) Android manifest: let AK Phone appear in the Share menu for text
mp = 'android/app/src/main/AndroidManifest.xml'
m = open(mp, encoding='utf-8').read()
must(m, '</activity>')
flt = ('<intent-filter><action android:name="android.intent.action.SEND" />'
       '<category android:name="android.intent.category.DEFAULT" />'
       '<data android:mimeType="text/plain" /></intent-filter>\n')
m = m.replace('</activity>', flt + '</activity>', 1)
open(mp, 'w', encoding='utf-8').write(m)

# 2) MainActivity: catch the shared text and pass it to the web page
jp = 'android/app/src/main/java/com/akphone/app/MainActivity.java'
j = open(jp, encoding='utf-8').read()

a = 'public static volatile MainActivity inst;'
must(j, a)
j = j.replace(a, a + '\n  public static volatile String pendingShare = "";', 1)

a = '@JavascriptInterface public void setBars'
must(j, a)
j = j.replace(a, '@JavascriptInterface public String consumeShare() { String t = pendingShare; pendingShare = ""; return t == null ? "" : t; }\n    ' + a, 1)

a = 'private void handleCall(Intent i) {'
must(j, a)
code = '''
    try {
      if (i != null && Intent.ACTION_SEND.equals(i.getAction()) && i.getType() != null && i.getType().startsWith("text/")) {
        String st = i.getStringExtra(Intent.EXTRA_TEXT);
        String sj = i.getStringExtra(Intent.EXTRA_SUBJECT);
        String all = (st != null && st.length() > 0) ? st : (sj == null ? "" : sj);
        i.setAction(Intent.ACTION_MAIN);
        i.removeExtra(Intent.EXTRA_TEXT);
        if (all.length() > 0) {
          pendingShare = all;
          getBridge().getWebView().postDelayed(() -> getBridge().getWebView().evaluateJavascript("window.akShareCheck&&window.akShareCheck()", null), 800);
        }
      }
    } catch (Exception e) { }'''
j = j.replace(a, a + code, 1)
open(jp, 'w', encoding='utf-8').write(j)
print("Share target added")
