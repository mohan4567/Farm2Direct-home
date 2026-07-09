import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import api from "../api/axios";
import { useAuth } from "../context/AuthContext";

const STATUS_COLORS = {
  pending: "bg-gray-200 text-gray-700",
  preparing: "bg-amber-100 text-amber-700",
  packed: "bg-blue-100 text-blue-700",
  out_for_delivery: "bg-purple-100 text-purple-700",
  delivered: "bg-green-100 text-green-700",
  cancelled: "bg-red-100 text-red-700",
};

export default function Dashboard() {
  const { user } = useAuth();
  const [orders, setOrders] = useState([]);

  useEffect(() => {
    api.get("/orders/orders/").then((res) => setOrders(res.data.results || res.data));
  }, []);

  return (
    <div className="max-w-5xl mx-auto px-6 py-10">
      <h1 className="font-display text-3xl font-bold mb-2">My Account</h1>
      <p className="text-gray-600 mb-8">Welcome back, {user?.username}!</p>

      <div className="glass rounded-xl p-6 mb-8">
        <h2 className="font-semibold mb-3">Profile</h2>
        <p className="text-sm">Email: {user?.email}</p>
        <p className="text-sm">Phone: {user?.phone_number || "—"}</p>
      </div>

      <h2 className="font-display text-xl font-bold mb-4">Order History</h2>
      {orders.length === 0 ? (
        <p className="text-gray-500">No orders yet. <Link to="/products" className="text-farm-green underline">Start shopping</Link></p>
      ) : (
        <div className="space-y-4">
          {orders.map((o) => (
            <div key={o.id} className="glass rounded-xl p-4 flex items-center justify-between flex-wrap gap-2">
              <div>
                <p className="font-semibold">#{o.order_number}</p>
                <p className="text-xs text-gray-500">{new Date(o.created_at).toLocaleDateString()} · {o.items.length} items</p>
              </div>
              <span className={`text-xs px-3 py-1 rounded-full font-medium ${STATUS_COLORS[o.status] || ""}`}>
                {o.status.replace(/_/g, " ")}
              </span>
              <p className="font-bold text-farm-green">₹{o.total_amount}</p>
              <Link to={`/order-success/${o.id}`} className="text-sm text-farm-green underline">View Details</Link>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
