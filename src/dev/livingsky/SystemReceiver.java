package dev.livingsky;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Boot, time / time-zone / locale change, app update: reschedule and re-render. Also the next alarm, and the launcher's city reset and day strip page. */
public class SystemReceiver extends BroadcastReceiver {
    @Override
    public void onReceive(Context c, Intent i) {
        if (WidgetUpdater.ids(c).length == 0) return;
        if (android.app.AlarmManager.ACTION_NEXT_ALARM_CLOCK_CHANGED.equals(i.getAction())) {
            android.util.Log.i(Locator.TAG, "NEXT_ALARM_CLOCK_CHANGED received");
            final PendingResult pr = goAsync();
            Updater.alarmChanged(c, pr::finish);
            return;
        }
        if ("dev.livingsky.RESET_CITY".equals(i.getAction())) {   // a picked city lasts until the user leaves home
            Prefs p = new Prefs(c);
            if (p.city().isEmpty()) return;
            p.edit().remove("city").commit();
            final PendingResult pr = goAsync();
            Updater.runAsync(c, "city reset", Updater.FETCH_FORCE, pr::finish);   // like a pick
            return;
        }
        if ("dev.livingsky.DAYS".equals(i.getAction())) {   // the launcher's swipe over the day strip: days [5 * page, 5 * page + 5)
            int page = Math.max(0, Math.min(2, i.getIntExtra("page", 0)));
            Prefs p = new Prefs(c);
            if (p.daysPage() == page) return;
            p.edit().putInt("daysPage", page).commit();
            final PendingResult pr = goAsync();
            Updater.runStrip(c, pr::finish);
            return;
        }
        Scheduler.ensure(c);
        final PendingResult pr = goAsync();
        Updater.runAsync(c, String.valueOf(i.getAction()).replace("android.intent.action.", ""), Updater.FETCH_NEVER, pr::finish);
        Scheduler.fetchSoon(c, false);
    }
}
