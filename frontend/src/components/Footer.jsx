import React from "react";
import { Link } from "react-router-dom";

export default function Footer() {
  return (
    <footer className="bg-farm-green text-white mt-16">
      <div className="max-w-7xl mx-auto px-6 py-10 grid grid-cols-2 md:grid-cols-4 gap-8 text-sm">
        <div>
          <h4 className="font-display text-lg font-bold mb-3">Farm2Direct Home</h4>
          <p className="text-farm-cream/80">Fresh from Farms. Direct to Your Home.</p>
        </div>
        <div>
          <h5 className="font-semibold mb-3">Shop</h5>
          <ul className="space-y-2 text-farm-cream/80">
            <li><Link to="/products">All Products</Link></li>
            <li><Link to="/products?category=organic-dairy">Organic Dairy</Link></li>
            <li><Link to="/products?category=organic-fruits">Organic Fruits</Link></li>
          </ul>
        </div>
        <div>
          <h5 className="font-semibold mb-3">Company</h5>
          <ul className="space-y-2 text-farm-cream/80">
            <li><Link to="/about">About Us</Link></li>
            <li><Link to="/contact">Contact</Link></li>
            <li><Link to="/faqs">FAQs</Link></li>
          </ul>
        </div>
        <div>
          <h5 className="font-semibold mb-3">Legal</h5>
          <ul className="space-y-2 text-farm-cream/80">
            <li><Link to="/privacy">Privacy Policy</Link></li>
            <li><Link to="/terms">Terms</Link></li>
            <li><Link to="/refund">Refund Policy</Link></li>
          </ul>
        </div>
      </div>
      <div className="border-t border-white/20 text-center text-xs py-4 text-farm-cream/70">
        © {new Date().getFullYear()} Farm2Direct Home. All rights reserved.
      </div>
    </footer>
  );
}
