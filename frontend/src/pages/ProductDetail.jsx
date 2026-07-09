import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";
import ProductCard from "../components/ProductCard";

export default function ProductDetail() {
  const { slug } = useParams();
  const { user } = useAuth();
  const { addToCart } = useCart();
  const navigate = useNavigate();
  const [product, setProduct] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const [activeImage, setActiveImage] = useState(0);
  const [message, setMessage] = useState("");

  useEffect(() => {
    api.get(`/products/products/${slug}/`).then((res) => setProduct(res.data));
  }, [slug]);

  if (!product) return <p className="text-center py-20">Loading...</p>;

  const images = product.images?.length
    ? product.images.map((i) => i.image)
    : [product.thumbnail || "https://placehold.co/600x450/2F6E45/FFF8EC?text=Farm2Direct"];

  const handleAddToCart = async (buyNow = false) => {
    if (!user) return navigate("/login");
    await addToCart(product.id, quantity);
    setMessage("Added to cart!");
    if (buyNow) navigate("/cart");
  };

  return (
    <div className="max-w-7xl mx-auto px-6 py-10">
      <div className="grid md:grid-cols-2 gap-10">
        <div>
          <img src={images[activeImage]} alt={product.name} className="w-full h-96 object-cover rounded-2xl shadow-md" />
          <div className="flex gap-2 mt-3">
            {images.map((img, i) => (
              <button key={i} onClick={() => setActiveImage(i)}>
                <img src={img} alt="" className={`w-16 h-16 object-cover rounded-lg border-2 ${i === activeImage ? "border-farm-green" : "border-transparent"}`} />
              </button>
            ))}
          </div>
          {product.video_url && (
            <a href={product.video_url} target="_blank" rel="noreferrer" className="text-sm text-farm-green underline mt-2 inline-block">
              ▶ Watch product video
            </a>
          )}
        </div>

        <div>
          <p className="text-sm text-farm-brown font-medium">{product.category_name}</p>
          <h1 className="font-display text-3xl font-bold">{product.name}</h1>

          {product.is_organic_certified && (
            <span className="inline-block bg-farm-green text-white text-xs px-3 py-1 rounded-full mt-2">
              🌿 Certified Organic {product.certification_number && `#${product.certification_number}`}
            </span>
          )}

          <div className="flex items-center gap-3 mt-4">
            <span className="text-3xl font-bold text-farm-green">₹{product.discounted_price}</span>
            {product.discount_percent > 0 && (
              <span className="text-lg text-gray-400 line-through">₹{product.price}</span>
            )}
            <span className="text-sm text-gray-500">/ {product.unit_quantity} {product.unit}</span>
          </div>

          <p className="mt-4 text-gray-600">{product.description}</p>

          {product.farmer_name && (
            <div className="mt-4 glass rounded-xl p-4 text-sm">
              <p className="font-semibold">👨‍🌾 Farmer: {product.farmer_name}</p>
              <p className="text-gray-500">📍 {product.farmer_location}</p>
            </div>
          )}

          <p className={`mt-4 text-sm ${product.in_stock ? "text-green-600" : "text-red-500"}`}>
            {product.in_stock ? `In Stock (${product.stock_quantity} available)` : "Out of Stock"}
          </p>

          <div className="flex items-center gap-4 mt-6">
            <div className="flex items-center border rounded-full">
              <button className="px-4 py-2" onClick={() => setQuantity(Math.max(1, quantity - 1))}>-</button>
              <span className="px-2">{quantity}</span>
              <button className="px-4 py-2" onClick={() => setQuantity(quantity + 1)}>+</button>
            </div>
            <button className="btn-primary" disabled={!product.in_stock} onClick={() => handleAddToCart(false)}>
              Add to Cart
            </button>
            <button className="btn-outline" disabled={!product.in_stock} onClick={() => handleAddToCart(true)}>
              Buy Now
            </button>
          </div>
          {message && <p className="text-sm text-farm-green mt-2">{message}</p>}

          <div className="mt-8 space-y-4 text-sm">
            {product.nutrition_info && (
              <div>
                <h3 className="font-semibold">Nutrition Information</h3>
                <p className="text-gray-600">{product.nutrition_info}</p>
              </div>
            )}
            {product.ingredients && (
              <div>
                <h3 className="font-semibold">Ingredients</h3>
                <p className="text-gray-600">{product.ingredients}</p>
              </div>
            )}
            {product.storage_instructions && (
              <div>
                <h3 className="font-semibold">Storage Instructions</h3>
                <p className="text-gray-600">{product.storage_instructions}</p>
              </div>
            )}
          </div>
        </div>
      </div>

      {product.related_products?.length > 0 && (
        <div className="mt-16">
          <h2 className="font-display text-2xl font-bold mb-6">Related Products</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            {product.related_products.map((p) => (
              <ProductCard key={p.id} product={p} />
            ))}
          </div>
        </div>
      )}

      {product.reviews?.length > 0 && (
        <div className="mt-16">
          <h2 className="font-display text-2xl font-bold mb-6">Customer Reviews</h2>
          <div className="space-y-4">
            {product.reviews.map((r) => (
              <div key={r.id} className="glass rounded-xl p-4">
                <div className="flex items-center gap-2">
                  <span className="font-semibold">{r.user_name}</span>
                  {r.is_verified_purchase && (
                    <span className="text-xs bg-farm-green text-white px-2 py-0.5 rounded-full">Verified Purchase</span>
                  )}
                  <span className="text-farm-gold">{"★".repeat(r.rating)}</span>
                </div>
                {r.title && <p className="font-medium mt-1">{r.title}</p>}
                <p className="text-gray-600 text-sm">{r.description}</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
