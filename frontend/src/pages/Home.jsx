import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import api from "../api/axios";
import ProductCard from "../components/ProductCard";
import AIAvatarWelcome from "../components/AIAvatarWelcome";

export default function Home() {
  const [featured, setFeatured] = useState([]);
  const [categories, setCategories] = useState([]);

  useEffect(() => {
    api.get("/products/products/?is_featured=true").then((res) => setFeatured(res.data.results || res.data));
    api.get("/products/categories/").then((res) => setCategories(res.data.results || res.data));
  }, []);

  return (
    <div>
      {/* Hero */}
      <section className="relative overflow-hidden bg-farm-gradient text-white">
        {/* animated clouds */}
        <div className="absolute top-6 left-0 text-6xl opacity-30 animate-drift">☁️</div>
        <div className="absolute top-20 left-0 text-4xl opacity-20 animate-drift" style={{ animationDelay: "8s" }}>☁️</div>

        <div className="max-w-7xl mx-auto px-6 py-20 grid md:grid-cols-2 gap-10 items-center relative z-10">
          <div>
            <motion.h1
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ duration: 0.6 }}
              className="font-display text-4xl md:text-5xl font-bold leading-tight"
            >
              Fresh from Farms.
              <br /> Direct to Your Home.
            </motion.h1>
            <p className="mt-4 text-lg text-farm-cream/90">
              India's premium organic dairy & farm products marketplace — connecting verified farmers directly with you.
            </p>
            <div className="mt-8 flex gap-4">
              <Link to="/products" className="bg-white text-farm-green font-semibold px-6 py-3 rounded-full shadow-md hover:bg-farm-cream transition">
                Shop Now
              </Link>
              <Link to="/products?category=organic-dairy" className="border-2 border-white px-6 py-3 rounded-full font-semibold hover:bg-white/10 transition">
                Explore Dairy
              </Link>
            </div>
          </div>
          <AIAvatarWelcome />
        </div>

        {/* animated trees / cow along the bottom */}
        <div className="relative z-10 flex justify-around text-5xl pb-6 opacity-90">
          <span className="animate-float">🌳</span>
          <span className="animate-float" style={{ animationDelay: "1s" }}>🐄</span>
          <span className="animate-float" style={{ animationDelay: "2s" }}>🥛</span>
          <span className="animate-float" style={{ animationDelay: "0.5s" }}>🥕</span>
          <span className="animate-float" style={{ animationDelay: "1.5s" }}>🌳</span>
        </div>
      </section>

      {/* Categories */}
      <section className="max-w-7xl mx-auto px-6 py-14">
        <h2 className="font-display text-2xl font-bold text-center mb-8">Shop by Category</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          {categories.map((cat) => (
            <Link
              key={cat.id}
              to={`/products?category=${cat.slug}`}
              className="glass rounded-2xl p-6 text-center hover:-translate-y-1 transition-transform"
            >
              <div className="text-4xl mb-2">🌿</div>
              <p className="font-semibold">{cat.name}</p>
              <p className="text-xs text-gray-500">{cat.product_count} products</p>
            </Link>
          ))}
        </div>
      </section>

      {/* Featured products */}
      <section className="max-w-7xl mx-auto px-6 py-14">
        <h2 className="font-display text-2xl font-bold text-center mb-8">Featured Offers</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
          {featured.map((p) => (
            <ProductCard key={p.id} product={p} />
          ))}
        </div>
        {featured.length === 0 && (
          <p className="text-center text-gray-500">
            No featured products yet — run <code>python manage.py seed_demo_data</code> on the backend.
          </p>
        )}
      </section>
    </div>
  );
}
