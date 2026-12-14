// file: ProductCatalog.jsx
// descr: indirect API call. react page/component which triggers the API call. 4 different Product UI states

import { useEffect, useState } from "react";
import { getProducts } from "../../api/products";
import { createCart, getCart, addCartItem } from "../../api/cart";
import ProductCard from "../../components/ProductCard";

// onNavigate parameter as component signature for Single page application SPA
function ProductCatalog({ onNavigate }) {
    const [products, setProducts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [successMessage, setSuccessMessage] = useState("");
    const [cartCount, setCartCount] = useState(0);
    const [error, setError] = useState(null);
    // survive page refresh // initialize react state
    const [cartToken, setCartToken] = useState(() =>
        localStorage.getItem("cart_token"),
    );
    useEffect(() => {
        async function loadCartCount() {
            if (!cartToken) {
                setCartCount(0);
                return;
            }
            try {
                const data = await getCart(cartToken);
                setCartCount(
                    data.items.reduce(
                        (total, item) => total + item.quantity,
                        0,
                    ),
                );
            } catch {
                setCartCount(0);
            }
        }
        loadCartCount();
    }, [cartToken]);

    useEffect(() => {
        async function loadProducts() {
            try {
                const data = await getProducts();
                setProducts(data);
            } catch {
                setError("Unable to load products.");
            } finally {
                setLoading(false);
            }
        }

        loadProducts();
    }, []);

    if (loading) {
        return (
            <main className="mx-auto max-w-7xl px-6 py-12">
                <p className="text-gray-600">Loading products...</p>
            </main>
        );
    }

    if (error) {
        return (
            <main className="mx-auto max-w-7xl px-6 py-12">
                <p
                    role="alert"
                    className="rounded-md border border-red-200 bg-red-50 p-4 text-red-700"
                >
                    {error}
                </p>
            </main>
        );
    }

    async function handleAddToCart(productVariantId) {
        setSuccessMessage("");
        setError(null);
        try {
            let data;

            if (cartToken) {
                try {
                    data = await addCartItem(cartToken, productVariantId, 1);
                } catch (error) {
                    if (error.status !== 404) {
                        throw error;
                    }

                    localStorage.removeItem("cart_token");
                    setCartToken(null);
                }
            }

            if (!data) {
                data = await createCart(productVariantId, 1);
            }

            const newCartToken = data.cart_token;
            setCartToken(newCartToken);
            localStorage.setItem("cart_token", newCartToken);
            const cartData = await getCart(newCartToken);
            setCartCount(
                cartData.items.reduce(
                    (total, item) => total + item.quantity,
                    0,
                ),
            );
            setSuccessMessage("Product added successfully to cart!");
        } catch {
            setError("Unable to add product to cart.");
        }
    }

    if (products.length === 0) {
        return (
            <main className="mx-auto max-w-7xl px-6 py-12">
                <h1 className="text-3xl font-bold text-gray-900">Products</h1>

                <p className="mt-4 text-gray-600">No products available.</p>
            </main>
        );
    }

    return (
        <main className="mx-auto max-w-7xl px-6 py-12">
            <header className="mb-8 flex items-start justify-between">
                <div>
                    <h1 className="text-3xl font-bold text-gray-900">
                        Products
                    </h1>

                    <p className="mt-2 text-gray-600">
                        Browse our available products.
                    </p>
                </div>

                <button
                    onClick={() => onNavigate("cart")}
                    className="inline-flex items-center gap-2 rounded-md bg-gray-900 px-5 py-2.5 text-sm font-semibold text-white shadow-sm transition-colors duration-200 hover:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-gray-900 focus:ring-offset-2"
                >
                    <i className="fa-solid fa-cart-shopping"></i>
                    View cart
                    {cartCount > 0 && (
                        <span className="flex h-5 min-w-5 items-center justify-center rounded-full bg-white px-1 text-xs font-bold text-gray-900">
                            {cartCount}
                        </span>
                    )}
                </button>
            </header>
            {successMessage && (
                <p
                    role="status"
                    aria-live="polite"
                    className="flex items-center gap-2 mt-2 text-sm font-medium text-green-600"
                >
                    <i
                        className="fa-solid fa-circle-check"
                        aria-hidden="true"
                    ></i>
                    {successMessage}
                </p>
            )}
            {error && (
                <p role="alert" className="text-red-600 text-sm mt-2">
                    {error}
                </p>
            )}

            <section className="mt-4 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
                {products.map((product) => (
                    <ProductCard
                        key={product.product_id}
                        product={product}
                        onAddToCart={handleAddToCart}
                    />
                ))}
            </section>
        </main>
    );
}

export default ProductCatalog;
