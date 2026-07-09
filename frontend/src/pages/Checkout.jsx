import React, { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api/axios";
import { useCart } from "../context/CartContext";

const PAYMENT_METHODS = [
  { value: "cod", label: "Cash on Delivery" },
  { value: "upi", label: "UPI (PhonePe / GPay / Paytm / BHIM)" },
  { value: "card", label: "Debit / Credit Card" },
  { value: "netbanking", label: "Net Banking" },
];

export default function Checkout() {
  const { cart, refreshCart } = useCart();
  const navigate = useNavigate();
  const [addresses, setAddresses] = useState([]);
  const [selectedAddress, setSelectedAddress] = useState(null);
  const [showAddressForm, setShowAddressForm] = useState(false);
  const [newAddress, setNewAddress] = useState({
    full_name: "", phone_number: "", line1: "", line2: "", city: "", state: "", pincode: "", label: "home",
  });
  const [couponCode, setCouponCode] = useState("");
  const [couponMessage, setCouponMessage] = useState("");
  const [paymentMethod, setPaymentMethod] = useState("cod");
  const [placing, setPlacing] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/auth/addresses/").then((res) => {
      const list = res.data.results || res.data;
      setAddresses(list);
      if (list.length) setSelectedAddress(list[0].id);
      else setShowAddressForm(true);
    });
  }, []);

  const saveAddress = async () => {
    const { data } = await api.post("/auth/addresses/", newAddress);
    setAddresses([...addresses, data]);
    setSelectedAddress(data.id);
    setShowAddressForm(false);
  };

  const applyCoupon = async () => {
    setCouponMessage("");
    try {
      const { data } = await api.post("/coupons/apply/", {
        code: couponCode,
        order_value: cart?.subtotal || 0,
      });
      setCouponMessage(data.message);
    } catch (err) {
      setCouponMessage(err.response?.data?.message || "Invalid coupon.");
    }
  };

  const placeOrder = async () => {
    setError("");
    if (!selectedAddress) {
      setError("Please select or add a delivery address.");
      return;
    }
    setPlacing(true);
    try {
      const { data: order } = await api.post("/orders/checkout/", {
        delivery_address: selectedAddress,
        coupon_code: couponCode,
        payment_method: paymentMethod,
      });

      const { data: payment } = await api.post("/payments/initiate/", {
        order: order.id,
        method: paymentMethod,
      });

      if (payment.status !== "success") {
        await api.post(`/payments/${payment.id}/sandbox_callback/`, {});
      }

      await refreshCart();
      navigate(`/order-success/${order.id}`);
    } catch (err) {
      setError(err.response?.data?.detail || "Something went wrong placing your order.");
    } finally {
      setPlacing(false);
    }
  };

  if (!cart || cart.items.length === 0) {
    return <p className="text-center py-20">Your cart is empty. <a href="/products" className="text-farm-green underline">Shop now</a></p>;
  }

  return (
    <div className="max-w-5xl mx-auto px-6 py-10 grid md:grid-cols-3 gap-8">
      <div className="md:col-span-2 space-y-6">
        {/* Address */}
        <div className="glass rounded-xl p-6">
          <h2 className="font-semibold mb-4">Delivery Address</h2>
          {addresses.map((a) => (
            <label key={a.id} className="flex items-start gap-3 mb-3 cursor-pointer">
              <input type="radio" checked={selectedAddress === a.id} onChange={() => setSelectedAddress(a.id)} className="mt-1" />
              <span className="text-sm">
                <strong>{a.full_name}</strong> ({a.phone_number}) — {a.line1}, {a.city}, {a.state} - {a.pincode}
              </span>
            </label>
          ))}
          {!showAddressForm && (
            <button className="text-sm text-farm-green underline" onClick={() => setShowAddressForm(true)}>+ Add new address</button>
          )}
          {showAddressForm && (
            <div className="grid grid-cols-2 gap-3 mt-3">
              <input className="border rounded-lg px-3 py-2 text-sm" placeholder="Full Name" value={newAddress.full_name} onChange={(e) => setNewAddress({ ...newAddress, full_name: e.target.value })} />
              <input className="border rounded-lg px-3 py-2 text-sm" placeholder="Phone Number" value={newAddress.phone_number} onChange={(e) => setNewAddress({ ...newAddress, phone_number: e.target.value })} />
              <input className="border rounded-lg px-3 py-2 text-sm col-span-2" placeholder="Address Line 1" value={newAddress.line1} onChange={(e) => setNewAddress({ ...newAddress, line1: e.target.value })} />
              <input className="border rounded-lg px-3 py-2 text-sm col-span-2" placeholder="Address Line 2 (optional)" value={newAddress.line2} onChange={(e) => setNewAddress({ ...newAddress, line2: e.target.value })} />
              <input className="border rounded-lg px-3 py-2 text-sm" placeholder="City" value={newAddress.city} onChange={(e) => setNewAddress({ ...newAddress, city: e.target.value })} />
              <input className="border rounded-lg px-3 py-2 text-sm" placeholder="State" value={newAddress.state} onChange={(e) => setNewAddress({ ...newAddress, state: e.target.value })} />
              <input className="border rounded-lg px-3 py-2 text-sm" placeholder="Pincode" value={newAddress.pincode} onChange={(e) => setNewAddress({ ...newAddress, pincode: e.target.value })} />
              <button className="btn-primary col-span-2" onClick={saveAddress}>Save Address</button>
            </div>
          )}
        </div>

        {/* Payment method */}
        <div className="glass rounded-xl p-6">
          <h2 className="font-semibold mb-4">Payment Method</h2>
          <p className="text-xs text-amber-600 mb-3">⚠️ Sandbox mode — no real transaction is processed.</p>
          {PAYMENT_METHODS.map((m) => (
            <label key={m.value} className="flex items-center gap-3 mb-2 cursor-pointer text-sm">
              <input type="radio" checked={paymentMethod === m.value} onChange={() => setPaymentMethod(m.value)} />
              {m.label}
            </label>
          ))}
        </div>
      </div>

      {/* Summary */}
      <div className="glass rounded-xl p-6 h-fit space-y-3">
        <h2 className="font-semibold">Order Summary</h2>
        <div className="flex justify-between text-sm"><span>Subtotal</span><span>₹{cart.subtotal}</span></div>
        <div className="flex gap-2">
          <input className="flex-1 border rounded-lg px-3 py-2 text-sm" placeholder="Coupon code" value={couponCode} onChange={(e) => setCouponCode(e.target.value)} />
          <button className="btn-outline !px-3 !py-2 text-xs" onClick={applyCoupon}>Apply</button>
        </div>
        {couponMessage && <p className="text-xs text-farm-green">{couponMessage}</p>}
        <p className="text-xs text-gray-500">GST and delivery charges are finalized when the order is placed.</p>
        {error && <p className="text-sm text-red-500">{error}</p>}
        <button className="btn-primary w-full" disabled={placing} onClick={placeOrder}>
          {placing ? "Placing Order..." : "Place Order"}
        </button>
      </div>
    </div>
  );
}
