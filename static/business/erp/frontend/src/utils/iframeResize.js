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
        window.location.origin,
    );
}
