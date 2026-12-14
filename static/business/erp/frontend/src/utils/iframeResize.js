export function reportFrameHeight() {
    const height = Math.max(
        document.body.scrollHeight,
        document.documentElement.scrollHeight,
    );

    window.parent.postMessage(
        {
            type: "erp-frame-height",
            height,
        },
        "http://127.0.0.1:5000",
    );
}
