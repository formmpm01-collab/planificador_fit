package com.fitlife.offline;

import android.app.AlarmManager;
import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.net.Uri;
import org.json.JSONArray;
import org.json.JSONObject;
import java.time.Instant;
import java.time.ZoneId;
import java.time.ZonedDateTime;

public final class ReminderReceiver extends BroadcastReceiver {
    private static SharedPreferences prefs(Context c) { return c.getSharedPreferences("local-reminders", Context.MODE_PRIVATE); }
    private static String stored(Context c) throws Exception {
        NativeSecrets.initialize(c);
        String value = NativeSecrets.loadSchedule();
        if (value != null) return value;
        value = prefs(c).getString("items", "[]");
        NativeSecrets.saveSchedule(value);
        prefs(c).edit().remove("items").commit();
        return value;
    }
    private static PendingIntent pending(Context c, String key) {
        Intent intent = new Intent(c, ReminderReceiver.class).setAction("com.fitlife.REMIND");
        intent.setData(Uri.parse("fitlife-reminder:" + Uri.encode(key)));
        return PendingIntent.getBroadcast(c, 0, intent, PendingIntent.FLAG_UPDATE_CURRENT | PendingIntent.FLAG_IMMUTABLE);
    }
    private static String key(JSONObject item) throws Exception { return item.getString("id") + ":" + item.getInt("version") + (item.getString("repeat").equals("none") ? "" : ":" + item.getString("timezone")); }
    private static long next(JSONObject item, boolean afterDelivery) throws Exception {
        ZonedDateTime time = Instant.parse(item.getString("remind_at")).atZone(ZoneId.of(item.getString("timezone")));
        String repeat = item.getString("repeat");
        long now = System.currentTimeMillis();
        if (repeat.equals("none")) return afterDelivery ? -1 : Math.max(now + 2000, time.toInstant().toEpochMilli());
        // Compute from the calendar clock, so changes of daylight saving time remain local.
        ZonedDateTime localNow = Instant.ofEpochMilli(now).atZone(time.getZone());
        if (time.isBefore(localNow)) {
            long days = java.time.temporal.ChronoUnit.DAYS.between(time.toLocalDate(), localNow.toLocalDate());
            time = time.plusDays(repeat.equals("weekly") ? (days / 7) * 7 : days);
        }
        while (time.toInstant().toEpochMilli() <= now) time = time.plusDays(repeat.equals("weekly") ? 7 : 1);
        return time.toInstant().toEpochMilli();
    }
    private static void schedule(Context c, JSONObject item, boolean afterDelivery) throws Exception {
        String key = key(item);
        if (item.getString("repeat").equals("none") && prefs(c).getBoolean("delivered:" + key, false)) return;
        long at = next(item, afterDelivery);
        if (at > 0) ((AlarmManager)c.getSystemService(Context.ALARM_SERVICE)).setAndAllowWhileIdle(AlarmManager.RTC_WAKEUP, at, pending(c,key));
    }
    public static void sync(Context c, String raw) {
        try {
            JSONArray next = new JSONArray(raw);
            if (next.length() > 1000) return;
            JSONArray old = new JSONArray(stored(c));
            for (int i=0;i<old.length();i++) {
                String oldKey = key(old.getJSONObject(i)); boolean found=false;
                for (int j=0;j<next.length();j++) if (key(next.getJSONObject(j)).equals(oldKey)) found=true;
                if (!found) {
                    ((AlarmManager)c.getSystemService(Context.ALARM_SERVICE)).cancel(pending(c,oldKey));
                    ((NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE)).cancel(oldKey.hashCode());
                }
            }
            for (int i=0;i<next.length();i++) {
                JSONObject item=next.getJSONObject(i); String k=key(item); boolean found=false;
                for (int j=0;j<old.length();j++) if (key(old.getJSONObject(j)).equals(k)) found=true;
                if (!found) schedule(c,item,false);
            }
            NativeSecrets.saveSchedule(next.toString());
        } catch (Exception ignored) { android.util.Log.w("FitLifeNative", "Reminder sync failed: " + ignored.getClass().getSimpleName()); }
    }
    public static void update(Context c, String raw, String removedId) {
        try {
            JSONObject change=raw.isEmpty() ? null : new JSONObject(raw);
            String ident=change == null ? removedId : change.getString("id");
            JSONArray old=new JSONArray(stored(c)), rows=new JSONArray();
            for (int i=0;i<old.length();i++) if (!old.getJSONObject(i).getString("id").equals(ident)) rows.put(old.getJSONObject(i));
            if (change != null && change.optBoolean("enabled",false)) rows.put(change);
            sync(c,rows.toString());
        } catch (Exception error) { android.util.Log.w("FitLifeNative", "Reminder update failed: " + error.getClass().getSimpleName()); }
    }
    @Override public void onReceive(Context c, Intent intent) {
        try {
            JSONArray items = new JSONArray(stored(c));
            if (Intent.ACTION_BOOT_COMPLETED.equals(intent.getAction()) || Intent.ACTION_MY_PACKAGE_REPLACED.equals(intent.getAction())) {
                for (int i=0;i<items.length();i++) schedule(c,items.getJSONObject(i),false);
                return;
            }
            if (!"com.fitlife.REMIND".equals(intent.getAction()) || intent.getData()==null) return;
            String requested=Uri.decode(intent.getData().getSchemeSpecificPart());
            for (int i=0;i<items.length();i++) {
                JSONObject item=items.getJSONObject(i);
                if (!key(item).equals(requested)) continue;
                if (item.getString("repeat").equals("none") && prefs(c).getBoolean("delivered:"+requested,false)) return;
                NotificationManager manager=(NotificationManager)c.getSystemService(Context.NOTIFICATION_SERVICE);
                manager.createNotificationChannel(new NotificationChannel("fitlife-reminders","Recordatorios personales",NotificationManager.IMPORTANCE_DEFAULT));
                Intent open=new Intent(c,MainActivity.class);
                PendingIntent action=PendingIntent.getActivity(c,0,open,PendingIntent.FLAG_UPDATE_CURRENT|PendingIntent.FLAG_IMMUTABLE);
                Notification notification=new Notification.Builder(c,"fitlife-reminders")
                    .setSmallIcon(R.drawable.ic_notification).setContentTitle("FitLife · Recordatorio")
                    .setContentText(item.getString("title")).setContentIntent(action).setAutoCancel(true)
                    .setVisibility(Notification.VISIBILITY_PRIVATE).build();
                try { manager.notify(requested.hashCode(),notification); } catch (SecurityException ignored) {}
                prefs(c).edit().putBoolean("delivered:"+requested,true).apply();
                schedule(c,item,true);
            }
        } catch (Exception ignored) {}
    }
}
