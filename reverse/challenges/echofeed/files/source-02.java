public final class SessionCodeBridge {
    public final native String deriveSessionCode(String username);
    static {
        System.loadLibrary("echofeed_legacy");
    }
}
