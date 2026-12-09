// file: /src/App.jsx
// descr: static iframe integration. conditional rendering based on components state

// import { BrowserRouter, Route, Routes } from "react-router-dom";

import { useState } from "react";

import CartPage from "./pages/public/CartPage";
import CheckoutCancel from "./pages/public/CheckoutCancel";
import CheckoutSuccess from "./pages/public/CheckoutSuccess";
import ProductCatalog from "./pages/public/ProductCatalog";

function getInitialView() {
    const params = new URLSearchParams(window.location.search);

    if (params.has("session_id")) {
        // stripe's return url determines which checkout view to show
        // set the success/cancel indicator in the url when configuring stripe
        return params.get("checkout") === "cancel"
            ? "checkout-cancel"
            : "checkout-success";
    }
    return "catalog";
}

function App() {
    const [currentView, setCurrentView] = useState(getInitialView);

    switch (currentView) {
        case "cart":
            return <CartPage onNavigate={setCurrentView} />;
        case "checkout-success":
            return <CheckoutSuccess onNavigate={setCurrentView} />;
        case "checkout-cancel":
            return <CheckoutCancel onNavigate={setCurrentView} />;
        default:
            return <ProductCatalog onNavigate={setCurrentView} />;
    }
}

export default App;
