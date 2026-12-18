import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { reportFrameHeight } from "./utils/iframeResize";
import "./index.css";
import App from "./App.jsx";

createRoot(document.getElementById("root")).render(
    <StrictMode>
        <App />
    </StrictMode>,
);

const observer = new ResizeObserver(reportFrameHeight);
observer.observe(document.body);
observer.observe(document.documentElement);

window.addEventListener("load", reportFrameHeight);
window.addEventListener("resize", reportFrameHeight);

requestAnimationFrame(reportFrameHeight);
