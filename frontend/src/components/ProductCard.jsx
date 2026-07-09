import React from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";

export default function ProductCard({ product }) {
  const img = product.thumbnail || "https://placehold.co/400x300/2F6E45/FFF8EC?text=Farm2Direct";

  return (
    <motion.div
      whileHover={{ y: -6 }}
      transition={{ type: "spring", stiffness: 300 }}
      className="glass rounded-2xl overflow-hidden"
    >
      <Link to={`/products/${product.slug}`}>
        <div className="relative">
          <img src={img} alt={product.name} className="w-full h-44 object-cover" />
          {product.discount_percent > 0 && (
            <span className="absolute top-2 left-2 bg-farm-gold text-white text-xs font-bold px-2 py-1 rounded-full">
              {product.discount_percent}% OFF
            </span>
          )}
          {product.is_organic_certified && (
            <span className="absolute top-2 right-2 bg-farm-green text-white text-xs px-2 py-1 rounded-full">
              🌿 Organic
            </span>
          )}
        </div>
        <div className="p-4">
          <p className="text-xs text-farm-brown font-medium">{product.category_name}</p>
          <h3 className="font-semibold text-gray-800 truncate">{product.name}</h3>
          <div className="flex items-center gap-2 mt-1">
            <span className="font-bold text-farm-green">₹{product.discounted_price}</span>
            {product.discount_percent > 0 && (
              <span className="text-xs text-gray-400 line-through">₹{product.price}</span>
            )}
            <span className="text-xs text-gray-500">/ {product.unit_quantity} {product.unit}</span>
          </div>
          {!product.in_stock && <p className="text-xs text-red-500 mt-1">Out of stock</p>}
        </div>
      </Link>
    </motion.div>
  );
}
