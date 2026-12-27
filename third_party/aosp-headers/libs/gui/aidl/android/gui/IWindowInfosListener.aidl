package android.gui;
import android.gui.WindowInfosUpdate;
/** @hide */
oneway interface IWindowInfosListener {
    void onWindowInfosChanged(in WindowInfosUpdate update);
}
