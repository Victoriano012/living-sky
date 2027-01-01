package dev.livingsky;

import android.app.Activity;
import android.content.Intent;
import android.graphics.Rect;
import android.os.Bundle;
import android.view.ContextThemeWrapper;
import android.view.Gravity;
import android.view.View;
import android.widget.FrameLayout;
import android.widget.PopupMenu;

/**
 * The city dropdown, opened by a tap on the place name: the cities of {@link Places#CITIES}, dropping down from the
 * name (an invisible, translucent activity, so the launcher behind it is only paused). A picked city is the whole
 * widget (skyline, name, weather at its coordinates) until SystemReceiver's RESET_CITY clears it.
 */
public class CityActivity extends Activity {
    @Override
    protected void onCreate(Bundle b) {
        super.onCreate(b);
        Rect r = getIntent().getSourceBounds();   // the tapped name, on screen
        FrameLayout root = new FrameLayout(this);
        View anchor = new View(this);
        root.addView(anchor);
        setContentView(root);
        PopupMenu menu = new PopupMenu(new ContextThemeWrapper(this, android.R.style.Theme_DeviceDefault), anchor, Gravity.END);
        Prefs prefs = new Prefs(this);
        String showing = prefs.city();
        Renderer.Input in = Updater.lastIn;
        if (showing.isEmpty() && in != null && in.sky.place != null) showing = in.sky.place.id;
        for (String id : Places.CITIES) {
            Places.Place p = Places.byId(this, id);
            if (p == null) continue;
            menu.getMenu().add(p.name).setCheckable(true).setChecked(id.equals(showing)).setOnMenuItemClickListener(item -> {
                prefs.edit().putString("city", id).commit();
                // the same path as a tap on the sky: fetch for the new place and render
                sendBroadcast(new Intent(this, TickReceiver.class).setAction(TickReceiver.ACTION_REFRESH));
                return true;
            });
        }
        menu.getMenu().setGroupCheckable(0, true, true);
        menu.setOnDismissListener(m -> finish());   // a pick or a tap outside
        root.post(() -> {
            int[] o = new int[2];
            root.getLocationOnScreen(o);
            FrameLayout.LayoutParams lp = new FrameLayout.LayoutParams(r == null ? 0 : r.width(), r == null ? 0 : r.height());
            lp.leftMargin = r == null ? 0 : r.left - o[0];
            lp.topMargin = r == null ? 0 : r.top - o[1];
            anchor.setLayoutParams(lp);
            anchor.post(menu::show);
        });
    }
}
