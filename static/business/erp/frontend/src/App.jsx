// file: App.jsx
// descr: manage SPA state APPlication, render public product catalog page. which calls the ProductCatalog api call. configure router. App.jsx responsible for defining the routes. main.jsx is the main entry point

import { useState } from "react";

import CartPage from "./pages/public/CartPage";
import CheckoutCancel from "./pages/public/CheckoutCancel";
import CheckoutSuccess from "./pages/public/CheckoutSuccess";
import ProductCatalog from "./pages/public/ProductCatalog";

function getIinitialPage() {
    const checkout = new URLSearchParams(
        window.location.search
    ).get("checkout");
    if (checkout === "success") {
        return "checkout/success";
    }
    if (checkout === "cance") {
        return "checkout/cancel";
    }
    return "catalog";
}


function App() {
    const [page, setPage] = useState("catalog");
    switch (page) {
        case "cart":
            return <CartPage onNavigate={setPage} />;
	case "checkout/success":
            return <CheckoutSuccess onNavigate={setPage} />;
        case "checkout/cancel":
            return <CheckoutCancel onNavigate={setPage} />;
        default:
            return <ProductCatalog onNavigate={setPage} />;
    }
}

export default App;
