/// <reference types="vitest/config" />

// descr: configure development/build tool; not react app

import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";

export default defineConfig({
    // generate relative path assets for dynamic route in flask portfolio
    base: "./",
    plugins: [react(), tailwindcss()],
});
