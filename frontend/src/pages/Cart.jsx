import React from "react";
import { Link, useNavigate } from "react-router-dom";
import { useCart } from "../context/CartContext";

export default function Cart() {
  const { cart, updateQuantity, removeItem } = useCart();
  const navigate = useNavigate();

  if (!cart || cart.items.length === 0) {
    return (
      <div className="max-w-3xl mx-auto px-6 py-20 text-center">
        <p className="text-6xl mb-4">🛒</p>
        <h2 className="font-display text-2xl font-bold mb-2">Your cart is empty</h2>
        <Link to="/products" className="btn-primary inline-block mt-4">Shop Products</Link>
      </div>
    );
  }

  return (
    <div className="max-w-5xl mx-auto px-6 py-10">
      <h1 className="font-display text-3xl font-bold mb-6">Your Cart</h1>
      <div className="grid md:grid-cols-3 gap-8">
        <div className="md:col-span-2 space-y-4">
          {cart.items.map((item) => (
            <div key={item.id} className="glass rounded-xl p-4 flex items-center gap-4">
              <img
                src={item.product_detail.thumbnail || "https://placehold.co/100x100/2F6E45/FFF8EC?text=F2D"}
                alt={item.product_detail.name}
                className="w-20 h-20 object-cover rounded-lg"
              />
              <div className="flex-1">
                <p className="font-semibold">{item.product_detail.name}</p>
                <p className="text-sm text-gray-500">₹{item.product_detail.discounted_price} / {item.product_detail.unit}</p>
                <div className="flex items-center gap-3 mt-2">
                  <div className="flex items-center border rounded-full">
                    <button className="px-3" onClick={() => updateQuantity(item.id, item.quantity - 1)}>-</button>
                    <span className="px-2">{item.quantity}</span>
                    <button className="px-3" onClick={() => updateQuantity(item.id, item.quantity + 1)}>+</button>
                  </div>
                  <button className="text-red-500 text-sm" onClick={() => removeItem(item.id)}>Remove</button>
                </div>
              </div>
              <p className="font-bold text-farm-green">₹{item.line_total}</p>
            </div>
          ))}
        </div>

        <div className="glass rounded-xl p-6 h-fit">
          <h2 className="font-semibold mb-4">Order Summary</h2>
          <div className="flex justify-between text-sm mb-2">
            <span>Subtotal</span>
            <span>₹{cart.subtotal}</span>
          </div>
          <p className="text-xs text-gray-500 mb-4">GST and delivery charges are calculated at checkout.</p>
          <button className="btn-primary w-full" onClick={() => navigate("/checkout")}>
            Proceed to Checkout
          </button>
        </div>
      </div>
    </div>
  );
}
