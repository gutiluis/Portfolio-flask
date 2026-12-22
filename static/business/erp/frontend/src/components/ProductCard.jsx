// file: ProductCard.jsx
// descr: extract product rendering into reusable ProductCard react component and tailwind CSS after functionality and tests. react controls what gets rendered and tailwind utility classes how it looks. React components file

// 1 react component. component count is based in react component definitions, not the number of jsx elements
function ProductCard({ product, onAddToCart }) {
    return (
        // jsx elements
        // tailwind CSS classes
        <article className="rounded-lg border border-gray-200 bg-white p-6 shadow-sm">
            {product.image_url && (
                <div className="mb-4 flex h-72 w-full items-center justify-center rounded-md bg-white p-2">
                    <img
                        src={product.image_url}
                        alt={product.name}
                        loading="lazy"
                        className="h-full w-full object-contain"
                    />
                </div>
            )}
            <div className="mb-4">
                <h2 className="text-xl font-semibold text-black">
                    {product.name}
                </h2>

                <p className="mt-1 text-sm text-gray-500">{product.category}</p>
                <p className="mt-1 text-sm text-gray-500">{product.brand}</p>
            </div>

            <p className="mb-5 text-gray-700">{product.description}</p>

            <div className="space-y-3">
                {product.variants.map((variant) => (
                    <div key={variant.id} className="rounded-md bg-gray-50 p-4">
                        <span className="text-lg font-bold text-gray-900">
                            Price: ${variant.price}
                        </span>
                        <p className="m1-1 text-xs text-gray-500">
                            Shipping and taxes calculated at Brikl checkout.
                        </p>

                        {(variant.color || variant.size) && (
                            <div className="mt-2 flex justify-between text-sm text-gray-600">
                                {variant.color && (
                                    <span>Color: {variant.color}</span>
                                )}

                                {variant.size && (
                                    <span>Size: {variant.size}</span>
                                )}
                            </div>
                        )}

                        <p
                            className={`mt-2 text-center text-sm font-medium ${
                                variant.is_in_stock
                                    ? "text-green-700"
                                    : "text-red-700"
                            }`}
                        >
                            {variant.is_in_stock ? "In stock" : "Out of stock"}
                        </p>
                        {product.url && (
                            <a
                                href={product.url}
                                target="_blank"
                                rel="noopener noreferrer"
                                className="mt-3 inline-block rounded-md bg-gray-900 px-4 py-2 text-sm font-medium text-white hover:bg-gray-800"
                            >
                                Buy on Brikl
                            </a>
                        )}
                    </div>
                ))}
            </div>
        </article>
    );
}

export default ProductCard;
