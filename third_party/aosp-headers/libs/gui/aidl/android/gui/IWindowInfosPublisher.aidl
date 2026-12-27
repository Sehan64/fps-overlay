package android.gui;
/** @hide */
interface IWindowInfosPublisher {
    void registerWindowInfosListener(in android.gui.IWindowInfosListener listener);
    void unregisterWindowInfosListener(in android.gui.IWindowInfosListener listener);
}
