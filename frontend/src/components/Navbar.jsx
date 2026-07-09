import React, { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useCart } from "../context/CartContext";

export default function Navbar() {
  const { user, logout } = useAuth();
  const { cart } = useCart();
  const [menuOpen, setMenuOpen] = useState(false);
  const navigate = useNavigate();
  const itemCount = cart?.item_count || 0;

  return (
    <nav className="sticky top-0 z-50 glass">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-3 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-2">
          <span className="text-2xl">🌾</span>
          <span className="font-display text-xl font-bold text-farm-green">Farm2Direct Home</span>
        </Link>

        <div className="hidden md:flex items-center gap-6 text-sm font-medium">
          <Link to="/" className="hover:text-farm-green">Home</Link>
          <Link to="/products" className="hover:text-farm-green">Products</Link>
          <Link to="/products?category=organic-dairy" className="hover:text-farm-green">Organic Dairy</Link>
          <Link to="/cart" className="hover:text-farm-green relative">
            🛒 Cart
            {itemCount > 0 && (
              <span className="absolute -top-2 -right-3 bg-farm-gold text-white text-xs rounded-full px-1.5 py-0.5">
                {itemCount}
              </span>
            )}
          </Link>
          {user ? (
            <>
              <Link to="/dashboard" className="hover:text-farm-green">My Account</Link>
              <button
                onClick={() => {
                  logout();
                  navigate("/");
                }}
                className="btn-outline !px-4 !py-1.5 text-xs"
              >
                Logout
              </button>
            </>
          ) : (
            <Link to="/login" className="btn-primary !px-4 !py-1.5 text-xs">Login</Link>
          )}
        </div>

        <button className="md:hidden text-2xl" onClick={() => setMenuOpen(!menuOpen)}>
          {menuOpen ? "✕" : "☰"}
        </button>
      </div>

      {menuOpen && (
        <div className="md:hidden px-4 pb-4 flex flex-col gap-3 text-sm font-medium">
          <Link to="/" onClick={() => setMenuOpen(false)}>Home</Link>
          <Link to="/products" onClick={() => setMenuOpen(false)}>Products</Link>
          <Link to="/cart" onClick={() => setMenuOpen(false)}>Cart ({itemCount})</Link>
          {user ? (
            <>
              <Link to="/dashboard" onClick={() => setMenuOpen(false)}>My Account</Link>
              <button className="text-left" onClick={() => { logout(); setMenuOpen(false); navigate("/"); }}>
                Logout
              </button>
            </>
          ) : (
            <Link to="/login" onClick={() => setMenuOpen(false)}>Login</Link>
          )}
        </div>
      )}
    </nav>
  );
}
