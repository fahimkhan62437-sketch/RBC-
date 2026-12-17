#!/usr/bin/env bash
set -euo pipefail

MAIN="android/app/src/main/java/com/rbccompany/app/MainActivity.java"
PKG_DIR="android/app/src/main/java/com/rbccompany/app"
PLUGIN="$PKG_DIR/WhatsAppBusinessPlugin.java"

mkdir -p "$PKG_DIR"
cat > "$PLUGIN" <<'JAVA'
package com.rbccompany.app;

import android.content.ActivityNotFoundException;
import android.content.Intent;
import android.net.Uri;

import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.PluginMethod;

@CapacitorPlugin(name = "WhatsAppBusiness")
public class WhatsAppBusinessPlugin extends Plugin {
    @PluginMethod
    public void open(PluginCall call) {
        String phone = call.getString("phone", "");
        String text = call.getString("text", "");
        try {
            Intent intent = new Intent(Intent.ACTION_SENDTO);
            intent.setData(Uri.parse("smsto:" + phone));
            intent.setPackage("com.whatsapp.w4b");
            intent.putExtra("sms_body", text);
            getActivity().startActivity(intent);
            call.resolve(new JSObject());
        } catch (ActivityNotFoundException e) {
            call.reject("WhatsApp Business نصب نیست یا قابل دسترسی نیست.");
        } catch (Exception e) {
            call.reject("بازکردن WhatsApp Business ممکن نشد.", e);
        }
    }
}
JAVA

cat > "$MAIN" <<'JAVA'
package com.rbccompany.app;

import android.os.Bundle;
import com.getcapacitor.BridgeActivity;

public class MainActivity extends BridgeActivity {
    @Override
    public void onCreate(Bundle savedInstanceState) {
        registerPlugin(WhatsAppBusinessPlugin.class);
        super.onCreate(savedInstanceState);
    }
}
JAVA
