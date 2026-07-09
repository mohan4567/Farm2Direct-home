import React, { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import api from "../api/axios";

export default function OrderSuccess() {
  const { orderId } = useParams();
  const [order, setOrder] = useState(null);

  useEffect(() => {
    api.get(`/orders/orders/${orderId}/`).then((res) => setOrder(res.data));
  }, [orderId]);

  if (!order) return <p className="text-center py-20">Loading order...</p>;

  return (
    <div className="max-w-2xl mx-auto px-6 py-16 text-center">
      <p className="text-6xl mb-4">✅</p>
      <h1 className="font-display text-3xl font-bold mb-2">Order Placed!</h1>
      <p className="text-gray-600 mb-6">Order #{order.order_number} — thank you for shopping with Farm2Direct Home.</p>

      <div className="glass rounded-xl p-6 text-left space-y-2">
        {order.items.map((item) => (
          <div key={item.id} className="flex justify-between text-sm">
            <span>{item.product_name} × {item.quantity}</span>
            <span>₹{item.line_total}</span>
          </div>
        ))}
        <hr className="my-2" />
        <div className="flex justify-between text-sm"><span>Subtotal</span><span>₹{order.subtotal}</span></div>
        <div className="flex justify-between text-sm"><span>GST</span><span>₹{order.gst_amount}</span></div>
        <div className="flex justify-between text-sm"><span>Delivery</span><span>₹{order.delivery_charge}</span></div>
        {order.discount_amount > 0 && (
          <div className="flex justify-between text-sm text-farm-green"><span>Discount ({order.coupon_code})</span><span>-₹{order.discount_amount}</span></div>
        )}
        <div className="flex justify-between font-bold text-lg mt-2"><span>Total</span><span>₹{order.total_amount}</span></div>
        <p className="text-xs text-gray-500 mt-2">Payment: {order.payment_method.toUpperCase()} · Status: {order.status.replace(/_/g, " ")}</p>
        <p className="text-xs text-gray-500">Delivery OTP (share with delivery agent): <strong>{order.delivery_otp}</strong></p>
      </div>

      <Link to="/dashboard" className="btn-primary inline-block mt-6">View My Orders</Link>
    </div>
  );
}
